"""
智能文档解析模块
基于AI的文档智能解析和信息提取
"""

import json
import os
import re
from datetime import datetime
from typing import Dict, List, Optional, Any, Union
from dataclasses import dataclass
from enum import Enum
import base64

class DocumentType(Enum):
    """文档类型枚举"""
    FINANCIAL_REPORT = "financial_report"
    LEGAL_OPINION = "legal_opinion"
    AUDIT_REPORT = "audit_report"
    BUSINESS_PLAN = "business_plan"
    CONTRACT = "contract"
    COMPANY_ARTICLES = "company_articles"
    OTHER = "other"

class ExtractionConfidence(Enum):
    """提取置信度等级"""
    HIGH = "high"      # 95%以上
    MEDIUM = "medium"  # 80-95%
    LOW = "low"        # 60-80%
    VERY_LOW = "very_low"  # 60%以下

@dataclass
class ExtractedField:
    """提取的字段信息"""
    field_name: str
    field_value: Any
    confidence: ExtractionConfidence
    source_text: str
    page_number: Optional[int] = None
    coordinates: Optional[Dict[str, float]] = None  # 在页面中的坐标

@dataclass
class DocumentParseResult:
    """文档解析结果"""
    document_id: str
    document_type: DocumentType
    total_pages: int
    extracted_fields: List[ExtractedField]
    processing_time: float
    ai_model_version: str
    warnings: List[str]
    errors: List[str]

class IntelligentDocumentParser:
    """
    智能文档解析器
    """
    
    def __init__(self, llm_config: Dict[str, Any] = None):
        """
        初始化智能文档解析器
        
        :param llm_config: LLM配置信息
        """
        self.llm_config = llm_config or {
            'model_name': 'private-llm-v1.0',
            'endpoint': 'http://internal-llm-service:8080',
            'api_key': 'internal_key'
        }
        
        # 支持的文件格式
        self.supported_formats = ['.pdf', '.docx', '.doc', '.txt', '.jpg', '.jpeg', '.png']
        
        # 预定义的提取模板
        self.extraction_templates = {
            DocumentType.FINANCIAL_REPORT: {
                'revenue': {'pattern': r'营业收入.*?(\d+(?:,\d{3})*(?:\.\d+)?)', 'unit': '元'},
                'net_profit': {'pattern': r'净利润.*?(\d+(?:,\d{3})*(?:\.\d+)?)', 'unit': '元'},
                'total_assets': {'pattern': r'资产总计.*?(\d+(?:,\d{3})*(?:\.\d+)?)', 'unit': '元'},
                'total_liabilities': {'pattern': r'负债总计.*?(\d+(?:,\d{3})*(?:\.\d+)?)', 'unit': '元'},
                'debt_ratio': {'pattern': r'资产负债率.*?(\d+(?:\.\d+)?%)', 'unit': '%'},
                'report_period': {'pattern': r'(\d{4}年\d{1,2}月\d{1,2}日)'}
            },
            DocumentType.LEGAL_OPINION: {
                'legal_firm': {'pattern': r'律师事务所[:：]\s*([^\n\r]+)'},
                'lawyer_name': {'pattern': r'律师[:：]\s*([^\n\r]+)'},
                'opinion_date': {'pattern': r'(\d{4}年\d{1,2}月\d{1,2}日)'},
                'legal_issues': {'pattern': r'法律问题[:：]\s*([^\n\r]+)'},
                'conclusion': {'pattern': r'结论[:：]\s*([^\n\r]+)'}
            },
            DocumentType.CONTRACT: {
                'contract_parties': {'pattern': r'甲方[:：]\s*([^\n\r]+).*?乙方[:：]\s*([^\n\r]+)'},
                'contract_amount': {'pattern': r'合同金额.*?(\d+(?:,\d{3})*(?:\.\d+)?)', 'unit': '元'},
                'contract_date': {'pattern': r'签署日期.*?(\d{4}年\d{1,2}月\d{1,2}日)'},
                'effective_date': {'pattern': r'生效日期.*?(\d{4}年\d{1,2}月\d{1,2}日)'},
                'termination_conditions': {'pattern': r'终止条件[:：]\s*([^\n\r]+)'}
            }
        }
        
        # 处理队列
        self.processing_queue = []
        self.processed_documents = {}
        
    def parse_document(self, file_path: str, document_type: DocumentType = None) -> DocumentParseResult:
        """
        解析文档
        
        :param file_path: 文档文件路径
        :param document_type: 文档类型，如果为None则自动识别
        :return: 解析结果
        """
        start_time = datetime.now()
        
        print(f"开始解析文档: {file_path}")
        
        # 验证文件
        if not self._validate_file(file_path):
            raise ValueError(f"不支持的文件格式或文件不存在: {file_path}")
        
        # 生成文档ID
        document_id = self._generate_document_id(file_path)
        
        # 文档类型识别
        if document_type is None:
            document_type = self._identify_document_type(file_path)
            
        print(f"识别文档类型: {document_type.value}")
        
        try:
            # 提取文本内容
            text_content = self._extract_text_content(file_path)
            
            # 获取文档页数
            total_pages = self._get_page_count(file_path)
            
            # AI智能提取
            extracted_fields = self._ai_extract_fields(text_content, document_type)
            
            # 后处理和验证
            validated_fields = self._validate_extracted_fields(extracted_fields, document_type)
            
            processing_time = (datetime.now() - start_time).total_seconds()
            
            result = DocumentParseResult(
                document_id=document_id,
                document_type=document_type,
                total_pages=total_pages,
                extracted_fields=validated_fields,
                processing_time=processing_time,
                ai_model_version=self.llm_config['model_name'],
                warnings=[],
                errors=[]
            )
            
            # 缓存结果
            self.processed_documents[document_id] = result
            
            print(f"文档解析完成，提取了 {len(validated_fields)} 个字段")
            return result
            
        except Exception as e:
            print(f"文档解析失败: {str(e)}")
            return DocumentParseResult(
                document_id=document_id,
                document_type=document_type,
                total_pages=0,
                extracted_fields=[],
                processing_time=(datetime.now() - start_time).total_seconds(),
                ai_model_version=self.llm_config['model_name'],
                warnings=[],
                errors=[str(e)]
            )
    
    def batch_parse_documents(self, file_paths: List[str]) -> List[DocumentParseResult]:
        """
        批量解析文档
        
        :param file_paths: 文档文件路径列表
        :return: 解析结果列表
        """
        print(f"开始批量解析 {len(file_paths)} 个文档")
        
        results = []
        for i, file_path in enumerate(file_paths, 1):
            print(f"正在处理第 {i}/{len(file_paths)} 个文档...")
            
            try:
                result = self.parse_document(file_path)
                results.append(result)
            except Exception as e:
                print(f"文档 {file_path} 解析失败: {e}")
                # 创建错误结果
                error_result = DocumentParseResult(
                    document_id=self._generate_document_id(file_path),
                    document_type=DocumentType.OTHER,
                    total_pages=0,
                    extracted_fields=[],
                    processing_time=0.0,
                    ai_model_version=self.llm_config['model_name'],
                    warnings=[],
                    errors=[str(e)]
                )
                results.append(error_result)
        
        print(f"批量解析完成，成功解析 {len([r for r in results if not r.errors])} 个文档")
        return results
    
    def _validate_file(self, file_path: str) -> bool:
        """验证文件是否存在且格式支持"""
        if not os.path.exists(file_path):
            return False
            
        file_ext = os.path.splitext(file_path)[1].lower()
        return file_ext in self.supported_formats
    
    def _generate_document_id(self, file_path: str) -> str:
        """生成文档ID"""
        file_name = os.path.basename(file_path)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        return f"doc_{timestamp}_{hash(file_name) % 10000:04d}"
    
    def _identify_document_type(self, file_path: str) -> DocumentType:
        """识别文档类型"""
        file_name = os.path.basename(file_path).lower()
        
        # 基于文件名的简单识别
        if any(keyword in file_name for keyword in ['财务报告', '财报', 'financial', '资产负债表']):
            return DocumentType.FINANCIAL_REPORT
        elif any(keyword in file_name for keyword in ['法律意见书', '律师', 'legal', 'opinion']):
            return DocumentType.LEGAL_OPINION
        elif any(keyword in file_name for keyword in ['审计报告', '审计', 'audit']):
            return DocumentType.AUDIT_REPORT
        elif any(keyword in file_name for keyword in ['商业计划书', '商业计划', 'business_plan']):
            return DocumentType.BUSINESS_PLAN
        elif any(keyword in file_name for keyword in ['合同', 'contract', '协议']):
            return DocumentType.CONTRACT
        elif any(keyword in file_name for keyword in ['公司章程', '章程', 'articles']):
            return DocumentType.COMPANY_ARTICLES
        else:
            return DocumentType.OTHER
    
    def _extract_text_content(self, file_path: str) -> str:
        """提取文档文本内容"""
        file_ext = os.path.splitext(file_path)[1].lower()
        
        # 模拟文本提取
        if file_ext == '.pdf':
            return self._extract_pdf_text(file_path)
        elif file_ext in ['.docx', '.doc']:
            return self._extract_word_text(file_path)
        elif file_ext == '.txt':
            return self._extract_txt_text(file_path)
        elif file_ext in ['.jpg', '.jpeg', '.png']:
            return self._extract_image_text(file_path)
        else:
            raise ValueError(f"不支持的文件格式: {file_ext}")
    
    def _extract_pdf_text(self, file_path: str) -> str:
        """从PDF提取文本（模拟）"""
        # 实际实现需要使用PyPDF2、pdfplumber等库
        return """
        XX科技有限公司
        2023年度财务报告
        
        一、财务状况
        营业收入：50,000,000元
        净利润：8,000,000元
        资产总计：80,000,000元
        负债总计：30,000,000元
        资产负债率：37.5%
        
        二、重要事项
        报告期内，公司业务稳定增长...
        """
    
    def _extract_word_text(self, file_path: str) -> str:
        """从Word文档提取文本（模拟）"""
        # 实际实现需要使用python-docx库
        return """
        法律意见书
        
        律师事务所：XX律师事务所
        律师：张某某
        日期：2024年1月15日
        
        法律问题：关于XX公司股权结构的合规性
        结论：经审查，该公司股权结构符合相关法律法规要求...
        """
    
    def _extract_txt_text(self, file_path: str) -> str:
        """从文本文件提取内容"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except UnicodeDecodeError:
            with open(file_path, 'r', encoding='gbk') as f:
                return f.read()
    
    def _extract_image_text(self, file_path: str) -> str:
        """从图片提取文本（OCR，模拟）"""
        # 实际实现需要使用tesseract、paddleocr等OCR工具
        return """
        合同
        
        甲方：XX投资有限公司
        乙方：YY科技有限公司
        
        合同金额：2,000,000元
        签署日期：2024年2月1日
        生效日期：2024年2月1日
        
        终止条件：任一方违约可终止合同...
        """
    
    def _get_page_count(self, file_path: str) -> int:
        """获取文档页数（模拟）"""
        # 实际实现需要根据文件类型使用不同的库
        return 5  # 模拟返回5页
    
    def _ai_extract_fields(self, text_content: str, document_type: DocumentType) -> List[ExtractedField]:
        """使用AI提取字段"""
        print("正在使用AI模型提取关键信息...")
        
        extracted_fields = []
        
        # 获取对应的提取模板
        template = self.extraction_templates.get(document_type, {})
        
        for field_name, field_config in template.items():
            pattern = field_config['pattern']
            matches = re.findall(pattern, text_content, re.IGNORECASE | re.MULTILINE)
            
            if matches:
                # 取第一个匹配结果
                value = matches[0] if isinstance(matches[0], str) else matches[0][0]
                
                # 清理和格式化值
                cleaned_value = self._clean_extracted_value(value, field_config.get('unit'))
                
                # 计算置信度（简化逻辑）
                confidence = self._calculate_confidence(value, pattern, text_content)
                
                # 查找源文本
                source_text = self._find_source_text(text_content, value)
                
                field = ExtractedField(
                    field_name=field_name,
                    field_value=cleaned_value,
                    confidence=confidence,
                    source_text=source_text,
                    page_number=1  # 简化，实际需要计算具体页码
                )
                
                extracted_fields.append(field)
        
        # 使用LLM进行深度提取（模拟）
        llm_fields = self._llm_extract_additional_fields(text_content, document_type)
        extracted_fields.extend(llm_fields)
        
        return extracted_fields
    
    def _clean_extracted_value(self, value: str, unit: str = None) -> Union[str, float, int]:
        """清理和格式化提取的值"""
        if not value:
            return value
            
        # 移除多余的空白字符
        cleaned = value.strip()
        
        # 如果是数字相关的值
        if unit in ['元', '%'] or re.match(r'[\d,\.]+', cleaned):
            # 移除千分位分隔符
            numeric_str = re.sub(r'[,，]', '', cleaned)
            
            # 提取数字
            numbers = re.findall(r'\d+(?:\.\d+)?', numeric_str)
            if numbers:
                try:
                    return float(numbers[0]) if '.' in numbers[0] else int(numbers[0])
                except ValueError:
                    pass
                    
        return cleaned
    
    def _calculate_confidence(self, value: str, pattern: str, full_text: str) -> ExtractionConfidence:
        """计算提取置信度"""
        # 简化的置信度计算逻辑
        if len(value) > 20:  # 值太长可能不准确
            return ExtractionConfidence.LOW
        elif re.search(pattern, full_text, re.IGNORECASE):
            return ExtractionConfidence.HIGH
        else:
            return ExtractionConfidence.MEDIUM
    
    def _find_source_text(self, full_text: str, value: str, context_length: int = 50) -> str:
        """查找提取值的上下文"""
        value_pos = full_text.find(value)
        if value_pos == -1:
            return value
            
        start = max(0, value_pos - context_length)
        end = min(len(full_text), value_pos + len(value) + context_length)
        
        return full_text[start:end].strip()
    
    def _llm_extract_additional_fields(self, text_content: str, document_type: DocumentType) -> List[ExtractedField]:
        """使用LLM提取额外字段（模拟）"""
        # 模拟LLM调用
        print("正在调用私有LLM进行深度信息提取...")
        
        additional_fields = []
        
        # 模拟LLM返回的结果
        if document_type == DocumentType.FINANCIAL_REPORT:
            additional_fields.extend([
                ExtractedField(
                    field_name="主要风险因素",
                    field_value="市场竞争加剧、原材料价格波动",
                    confidence=ExtractionConfidence.HIGH,
                    source_text="主要风险因素包括：市场竞争加剧、原材料价格波动等",
                    page_number=3
                ),
                ExtractedField(
                    field_name="会计师事务所",
                    field_value="XX会计师事务所",
                    confidence=ExtractionConfidence.MEDIUM,
                    source_text="审计机构：XX会计师事务所"
                )
            ])
        elif document_type == DocumentType.CONTRACT:
            additional_fields.extend([
                ExtractedField(
                    field_name="违约责任",
                    field_value="违约方应承担违约金并赔偿损失",
                    confidence=ExtractionConfidence.HIGH,
                    source_text="违约责任：违约方应承担违约金并赔偿损失"
                )
            ])
        
        return additional_fields
    
    def _validate_extracted_fields(self, fields: List[ExtractedField], document_type: DocumentType) -> List[ExtractedField]:
        """验证和后处理提取的字段"""
        validated_fields = []
        
        for field in fields:
            # 验证字段值的合理性
            if self._is_valid_field_value(field, document_type):
                validated_fields.append(field)
            else:
                # 降低置信度或排除
                field.confidence = ExtractionConfidence.LOW
                validated_fields.append(field)
        
        return validated_fields
    
    def _is_valid_field_value(self, field: ExtractedField, document_type: DocumentType) -> bool:
        """验证字段值是否合理"""
        # 简化的验证逻辑
        if field.field_name in ['revenue', 'net_profit', 'total_assets']:
            # 财务数字应该大于0
            if isinstance(field.field_value, (int, float)) and field.field_value <= 0:
                return False
        
        if field.field_name == 'debt_ratio':
            # 资产负债率应该在0-100%之间
            if isinstance(field.field_value, (int, float)) and not (0 <= field.field_value <= 100):
                return False
        
        return True
    
    def get_extraction_summary(self, document_id: str) -> Dict[str, Any]:
        """获取提取结果摘要"""
        if document_id not in self.processed_documents:
            raise ValueError(f"文档 {document_id} 未找到")
        
        result = self.processed_documents[document_id]
        
        # 按置信度分组
        confidence_groups = {
            'high_confidence': [],
            'medium_confidence': [],
            'low_confidence': []
        }
        
        for field in result.extracted_fields:
            if field.confidence == ExtractionConfidence.HIGH:
                confidence_groups['high_confidence'].append(field.field_name)
            elif field.confidence == ExtractionConfidence.MEDIUM:
                confidence_groups['medium_confidence'].append(field.field_name)
            else:
                confidence_groups['low_confidence'].append(field.field_name)
        
        return {
            'document_id': document_id,
            'document_type': result.document_type.value,
            'total_fields_extracted': len(result.extracted_fields),
            'processing_time': result.processing_time,
            'confidence_distribution': confidence_groups,
            'ai_generated_count': len([f for f in result.extracted_fields if 'AI提取' in f.source_text]),
            'has_errors': bool(result.errors),
            'error_count': len(result.errors)
        }

# 示例用法
if __name__ == '__main__':
    print("=== 智能文档解析演示 ===")
    
    # 创建文档解析器
    parser = IntelligentDocumentParser()
    
    # 模拟文档文件
    test_documents = [
        "/path/to/financial_report.pdf",
        "/path/to/legal_opinion.docx", 
        "/path/to/audit_report.pdf"
    ]
    
    # 由于是演示，我们直接模拟解析过程
    print("开始解析示例文档...")
    
    # 模拟单个文档解析
    mock_result = DocumentParseResult(
        document_id="doc_20240101_1234",
        document_type=DocumentType.FINANCIAL_REPORT,
        total_pages=10,
        extracted_fields=[
            ExtractedField(
                field_name="revenue",
                field_value=50000000,
                confidence=ExtractionConfidence.HIGH,
                source_text="营业收入：50,000,000元",
                page_number=2
            ),
            ExtractedField(
                field_name="net_profit", 
                field_value=8000000,
                confidence=ExtractionConfidence.HIGH,
                source_text="净利润：8,000,000元",
                page_number=2
            ),
            ExtractedField(
                field_name="主要风险因素",
                field_value="市场竞争加剧、原材料价格波动",
                confidence=ExtractionConfidence.MEDIUM,
                source_text="主要风险因素包括：市场竞争加剧、原材料价格波动等",
                page_number=5
            )
        ],
        processing_time=3.5,
        ai_model_version="private-llm-v1.0",
        warnings=[],
        errors=[]
    )
    
    # 显示解析结果
    print(f"\n解析结果:")
    print(f"文档ID: {mock_result.document_id}")
    print(f"文档类型: {mock_result.document_type.value}")
    print(f"总页数: {mock_result.total_pages}")
    print(f"提取字段数: {len(mock_result.extracted_fields)}")
    print(f"处理时间: {mock_result.processing_time}秒")
    
    print(f"\n提取的关键信息:")
    for field in mock_result.extracted_fields:
        print(f"- {field.field_name}: {field.field_value}")
        print(f"  置信度: {field.confidence.value}")
        print(f"  来源: {field.source_text[:50]}...")
        print()
    
    # 模拟摘要
    parser.processed_documents["doc_20240101_1234"] = mock_result
    summary = parser.get_extraction_summary("doc_20240101_1234")
    
    print(f"提取摘要:")
    print(f"- 总提取字段: {summary['total_fields_extracted']}")
    print(f"- 高置信度字段: {len(summary['confidence_distribution']['high_confidence'])}")
    print(f"- 中等置信度字段: {len(summary['confidence_distribution']['medium_confidence'])}")
    print(f"- 低置信度字段: {len(summary['confidence_distribution']['low_confidence'])}")
