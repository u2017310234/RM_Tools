"""
验证EWS项目结构和模块导入

这个脚本检查所有核心模块是否可以正确导入，以及基本功能是否正常。
"""
import sys
import importlib
from pathlib import Path

# 将ews目录添加到Python路径
ews_path = Path(__file__).parent
if str(ews_path) not in sys.path:
    sys.path.insert(0, str(ews_path.parent))

def test_import(module_name):
    """测试模块导入"""
    try:
        importlib.import_module(module_name)
        print(f"✅ {module_name}")
        return True
    except Exception as e:
        print(f"❌ {module_name}: {str(e)}")
        return False

def verify_structure():
    """验证项目结构"""
    print("\n" + "="*60)
    print("EWS 项目结构验证")
    print("="*60)
    
    # 核心模块
    print("\n📦 核心模块导入测试:")
    modules = [
        "ews.config",
        "ews.orchestrator.models",
        "ews.orchestrator.router",
        "ews.toolbox.tool_definitions",
        "ews.agent_core.agent_executor",
        "ews.output.schemas",
    ]
    
    results = []
    for module in modules:
        results.append(test_import(module))
    
    # Playbooks
    print("\n📚 Playbooks导入测试:")
    playbooks = [
        "ews.agent_core.playbooks.playbook_1_market",
        "ews.agent_core.playbooks.playbook_2_operations",
        "ews.agent_core.playbooks.playbook_3_supply_chain",
        "ews.agent_core.playbooks.playbook_4_legal",
        "ews.agent_core.playbooks.playbook_5_governance",
        "ews.agent_core.playbooks.playbook_6_financials",
        "ews.agent_core.playbooks.playbook_7_confidence",
    ]
    
    for playbook in playbooks:
        results.append(test_import(playbook))
    
    # 测试模块
    print("\n🧪 测试模块:")
    test_import("ews.tests.test_ews")
    
    # 功能验证
    print("\n⚙️  功能验证:")
    
    try:
        from ews.orchestrator.router import list_playbooks
        playbooks_dict = list_playbooks()
        print(f"✅ Playbooks注册表: {len(playbooks_dict)}个剧本")
    except Exception as e:
        print(f"❌ Playbooks注册表: {str(e)}")
        results.append(False)
    
    try:
        from ews.toolbox.tool_definitions import list_tools
        tools = list_tools()
        print(f"✅ 工具注册表: {len(tools)}个工具")
    except Exception as e:
        print(f"❌ 工具注册表: {str(e)}")
        results.append(False)
    
    try:
        from ews.orchestrator.models import RawEvent
        test_event = RawEvent(
            source="test",
            timestamp="2025-11-03T00:00:00Z",
            content="测试事件",
            metadata={}
        )
        print(f"✅ 数据模型创建: RawEvent")
    except Exception as e:
        print(f"❌ 数据模型创建: {str(e)}")
        results.append(False)
    
    try:
        from ews.output.schemas import RiskReport, RiskLevel
        test_report = RiskReport(
            customer_id="TEST",
            trigger_event_summary="测试",
            playbook_used="test",
            risk_level=RiskLevel.INFO,
            analysis_summary="测试",
            detailed_reasoning="测试"
        )
        print(f"✅ 输出模型创建: RiskReport")
    except Exception as e:
        print(f"❌ 输出模型创建: {str(e)}")
        results.append(False)
    
    # 文件检查
    print("\n📄 文档文件检查:")
    docs = [
        "README.md",
        "QUICKSTART.md",
        "DOCUMENTATION.md",
        "ARCHITECTURE.md",
        "PROJECT_STRUCTURE.md",
    ]
    
    for doc in docs:
        doc_path = ews_path / doc
        if doc_path.exists():
            print(f"✅ {doc}")
        else:
            print(f"❌ {doc} (未找到)")
            results.append(False)
    
    # 配置文件检查
    print("\n⚙️  配置文件检查:")
    configs = [
        "requirements.txt",
        "setup.py",
        "config.py",
        ".gitignore",
    ]
    
    for config in configs:
        config_path = ews_path / config
        if config_path.exists():
            print(f"✅ {config}")
        else:
            print(f"❌ {config} (未找到)")
            results.append(False)
    
    # 总结
    print("\n" + "="*60)
    success_count = sum(results)
    total_count = len(results)
    success_rate = (success_count / total_count * 100) if total_count > 0 else 0
    
    print(f"验证结果: {success_count}/{total_count} 通过 ({success_rate:.1f}%)")
    
    if all(results):
        print("✅ 所有验证通过！项目结构完整，可以开始使用。")
        print("\n建议下一步:")
        print("1. 运行演示: python demo.py")
        print("2. 运行测试: pytest tests/ -v")
        print("3. 阅读文档: 查看 QUICKSTART.md")
    else:
        print("⚠️  部分验证失败，请检查上述错误信息。")
    
    print("="*60)
    
    return all(results)

if __name__ == "__main__":
    success = verify_structure()
    sys.exit(0 if success else 1)
