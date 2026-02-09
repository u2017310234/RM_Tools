"""
LLM Integration Module

This module provides unified interface for different LLM providers:
- OpenAI (GPT-4)
- Anthropic (Claude)
- Google (Gemini)
"""
from typing import List, Dict, Any, Optional
from config import Config


class LLMClient:
    """Unified LLM client supporting multiple providers"""
    
    def __init__(self, provider: Optional[str] = None, api_key: Optional[str] = None, model: Optional[str] = None):
        """
        Initialize LLM client
        
        Args:
            provider: LLM provider ("openai", "anthropic", "gemini")
            api_key: API key (if None, will use config)
            model: Model name (if None, will use config default)
        """
        self.provider = provider or Config.DEFAULT_LLM_PROVIDER
        
        llm_config = Config.get_llm_config()
        self.api_key = api_key or llm_config["api_key"]
        self.model = model or llm_config["model"]
        
        if not self.api_key:
            raise ValueError(f"API key not provided for {self.provider}")
        
        self._client = None
        self._initialize_client()
    
    def _initialize_client(self):
        """Initialize the appropriate LLM client"""
        if self.provider == "openai":
            self._initialize_openai()
        elif self.provider == "anthropic":
            self._initialize_anthropic()
        elif self.provider == "gemini":
            self._initialize_gemini()
        else:
            raise ValueError(f"Unsupported provider: {self.provider}")
    
    def _initialize_openai(self):
        """Initialize OpenAI client"""
        try:
            import openai
            self._client = openai.OpenAI(api_key=self.api_key)
        except ImportError:
            raise ImportError("OpenAI library not installed. Run: pip install openai")
    
    def _initialize_anthropic(self):
        """Initialize Anthropic client"""
        try:
            import anthropic
            self._client = anthropic.Anthropic(api_key=self.api_key)
        except ImportError:
            raise ImportError("Anthropic library not installed. Run: pip install anthropic")
    
    def _initialize_gemini(self):
        """Initialize Gemini client"""
        try:
            import google.generativeai as genai
            genai.configure(api_key=self.api_key)
            self._client = genai.GenerativeModel(self.model)
        except ImportError:
            raise ImportError("Google Generative AI library not installed. Run: pip install google-generativeai")
    
    def call(self, messages: List[Dict[str, str]], temperature: float = 0.7, max_tokens: int = 2000) -> str:
        """
        Call LLM with unified interface
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
        
        Returns:
            LLM response text
        """
        if self.provider == "openai":
            return self._call_openai(messages, temperature, max_tokens)
        elif self.provider == "anthropic":
            return self._call_anthropic(messages, temperature, max_tokens)
        elif self.provider == "gemini":
            return self._call_gemini(messages, temperature, max_tokens)
    
    def _call_openai(self, messages: List[Dict[str, str]], temperature: float, max_tokens: int) -> str:
        """Call OpenAI API"""
        try:
            response = self._client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )
            return response.choices[0].message.content
        except Exception as e:
            raise RuntimeError(f"OpenAI API call failed: {str(e)}")
    
    def _call_anthropic(self, messages: List[Dict[str, str]], temperature: float, max_tokens: int) -> str:
        """Call Anthropic API"""
        try:
            # Anthropic expects system message separately
            system_message = None
            conversation_messages = []
            
            for msg in messages:
                if msg["role"] == "system":
                    system_message = msg["content"]
                else:
                    conversation_messages.append({
                        "role": msg["role"],
                        "content": msg["content"]
                    })
            
            response = self._client.messages.create(
                model=self.model,
                system=system_message,
                messages=conversation_messages,
                temperature=temperature,
                max_tokens=max_tokens
            )
            return response.content[0].text
        except Exception as e:
            raise RuntimeError(f"Anthropic API call failed: {str(e)}")
    
    def _call_gemini(self, messages: List[Dict[str, str]], temperature: float, max_tokens: int) -> str:
        """Call Gemini API"""
        try:
            # Convert messages to Gemini format
            # Gemini uses a simpler chat format
            conversation = []
            system_instruction = None
            
            for msg in messages:
                if msg["role"] == "system":
                    system_instruction = msg["content"]
                elif msg["role"] == "user":
                    conversation.append({"role": "user", "parts": [msg["content"]]})
                elif msg["role"] == "assistant":
                    conversation.append({"role": "model", "parts": [msg["content"]]})
            
            # Configure generation
            generation_config = {
                "temperature": temperature,
                "max_output_tokens": max_tokens,
            }
            
            # If we have system instruction, recreate model with it
            if system_instruction:
                import google.generativeai as genai
                model = genai.GenerativeModel(
                    self.model,
                    system_instruction=system_instruction
                )
            else:
                model = self._client
            
            # Start chat and send message
            if len(conversation) > 1:
                # Multi-turn conversation
                chat = model.start_chat(history=conversation[:-1])
                response = chat.send_message(
                    conversation[-1]["parts"][0],
                    generation_config=generation_config
                )
            else:
                # Single message
                response = model.generate_content(
                    conversation[0]["parts"][0],
                    generation_config=generation_config
                )
            
            return response.text
        except Exception as e:
            raise RuntimeError(f"Gemini API call failed: {str(e)}")
    
    def call_with_tools(self, messages: List[Dict[str, str]], tools: List[Dict[str, Any]], 
                       temperature: float = 0.7) -> Dict[str, Any]:
        """
        Call LLM with function calling / tool use capability
        
        Args:
            messages: Conversation messages
            tools: Tool definitions
            temperature: Sampling temperature
        
        Returns:
            Dict with 'type' ('text' or 'tool_call') and content
        """
        if self.provider == "openai":
            return self._call_openai_with_tools(messages, tools, temperature)
        elif self.provider == "anthropic":
            return self._call_anthropic_with_tools(messages, tools, temperature)
        elif self.provider == "gemini":
            return self._call_gemini_with_tools(messages, tools, temperature)
    
    def _call_openai_with_tools(self, messages: List[Dict[str, str]], tools: List[Dict[str, Any]], 
                                temperature: float) -> Dict[str, Any]:
        """Call OpenAI with function calling"""
        try:
            response = self._client.chat.completions.create(
                model=self.model,
                messages=messages,
                tools=tools,
                temperature=temperature
            )
            
            message = response.choices[0].message
            
            if message.tool_calls:
                return {
                    "type": "tool_call",
                    "tool_calls": [
                        {
                            "name": tc.function.name,
                            "arguments": tc.function.arguments
                        }
                        for tc in message.tool_calls
                    ]
                }
            else:
                return {
                    "type": "text",
                    "content": message.content
                }
        except Exception as e:
            raise RuntimeError(f"OpenAI tool call failed: {str(e)}")
    
    def _call_anthropic_with_tools(self, messages: List[Dict[str, str]], tools: List[Dict[str, Any]], 
                                   temperature: float) -> Dict[str, Any]:
        """Call Anthropic with tool use"""
        try:
            system_message = None
            conversation_messages = []
            
            for msg in messages:
                if msg["role"] == "system":
                    system_message = msg["content"]
                else:
                    conversation_messages.append(msg)
            
            response = self._client.messages.create(
                model=self.model,
                system=system_message,
                messages=conversation_messages,
                tools=tools,
                temperature=temperature,
                max_tokens=2000
            )
            
            # Check if response contains tool use
            for content_block in response.content:
                if content_block.type == "tool_use":
                    return {
                        "type": "tool_call",
                        "tool_calls": [
                            {
                                "name": content_block.name,
                                "arguments": content_block.input
                            }
                        ]
                    }
            
            # Text response
            return {
                "type": "text",
                "content": response.content[0].text
            }
        except Exception as e:
            raise RuntimeError(f"Anthropic tool call failed: {str(e)}")
    
    def _call_gemini_with_tools(self, messages: List[Dict[str, str]], tools: List[Dict[str, Any]], 
                               temperature: float) -> Dict[str, Any]:
        """Call Gemini with function calling"""
        try:
            import google.generativeai as genai
            
            # Convert tools to Gemini format
            gemini_tools = []
            for tool in tools:
                if tool["type"] == "function":
                    func = tool["function"]
                    gemini_tools.append(
                        genai.types.Tool(
                            function_declarations=[
                                genai.types.FunctionDeclaration(
                                    name=func["name"],
                                    description=func["description"],
                                    parameters=func.get("parameters", {})
                                )
                            ]
                        )
                    )
            
            # Convert messages
            conversation = []
            system_instruction = None
            
            for msg in messages:
                if msg["role"] == "system":
                    system_instruction = msg["content"]
                elif msg["role"] == "user":
                    conversation.append({"role": "user", "parts": [msg["content"]]})
                elif msg["role"] == "assistant":
                    conversation.append({"role": "model", "parts": [msg["content"]]})
            
            # Create model with tools
            model = genai.GenerativeModel(
                self.model,
                system_instruction=system_instruction,
                tools=gemini_tools
            )
            
            # Generate response
            generation_config = {"temperature": temperature}
            
            if len(conversation) > 1:
                chat = model.start_chat(history=conversation[:-1])
                response = chat.send_message(
                    conversation[-1]["parts"][0],
                    generation_config=generation_config
                )
            else:
                response = model.generate_content(
                    conversation[0]["parts"][0],
                    generation_config=generation_config,
                    tools=gemini_tools
                )
            
            # Check for function calls
            if response.candidates[0].content.parts[0].function_call:
                fc = response.candidates[0].content.parts[0].function_call
                return {
                    "type": "tool_call",
                    "tool_calls": [
                        {
                            "name": fc.name,
                            "arguments": dict(fc.args)
                        }
                    ]
                }
            
            return {
                "type": "text",
                "content": response.text
            }
        except Exception as e:
            raise RuntimeError(f"Gemini tool call failed: {str(e)}")


def get_llm_client(provider: Optional[str] = None) -> LLMClient:
    """
    Factory function to get LLM client
    
    Args:
        provider: LLM provider name (if None, uses config default)
    
    Returns:
        LLMClient instance
    """
    return LLMClient(provider=provider)
