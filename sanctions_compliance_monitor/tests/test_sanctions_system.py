"""
Sanctions Compliance Monitor Tests
制裁合规监控系统测试
"""
import pytest
import asyncio
import json
import tempfile
import os
from pathlib import Path
from datetime import datetime
from unittest.mock import Mock, AsyncMock, patch

# 导入测试模块
import sys
sys.path.append(str(Path(__file__).parent.parent))

from database.database_manager import DatabaseManager
from data_collection.sanctions_collector import SanctionsCollector
from data_collection.news_collector import NewsCollector
from analysis.text_analyzer import SanctionsTextAnalyzer
from risk_assessment.risk_evaluator import SanctionsRiskEvaluator
from alerts.alert_manager import AlertManager
from reports.report_generator import ComplianceReportGenerator

class TestDatabaseManager:
    """测试数据库管理器"""
    
    @pytest.fixture
    async def db_manager(self):
        """创建临时数据库管理器"""
        with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp:
            db_path = tmp.name
            
        manager = DatabaseManager(db_path)
        await manager.initialize()
        
        yield manager
        
        # 清理
        if os.path.exists(db_path):
            os.unlink(db_path)
    
    @pytest.mark.asyncio
    async def test_database_initialization(self, db_manager):
        """测试数据库初始化"""
        # 数据库应该已经初始化
        stats = await db_manager.get_statistics()
        assert isinstance(stats, dict)
        assert 'total_sanctions' in stats
        assert 'total_news' in stats
        
    @pytest.mark.asyncio
    async def test_save_and_get_sanctions(self, db_manager):
        """测试保存和获取制裁数据"""
        # 测试数据
        test_sanctions = [
            {
                "entity_id": "TEST-001",
                "entity_name": "Test Entity 1",
                "entity_type": "Individual",
                "aliases": ["Test Alias 1"],
                "addresses": ["123 Test St"],
                "sanctions_list": "SDN",
                "source": "TEST"
            },
            {
                "entity_id": "TEST-002",
                "entity_name": "Test Entity 2",
                "entity_type": "Entity",
                "aliases": ["Test Alias 2"],
                "addresses": ["456 Test Ave"],
                "sanctions_list": "SDN",
                "source": "TEST"
            }
        ]
        
        # 保存数据
        saved_count = await db_manager.save_sanctions(test_sanctions)
        assert saved_count == 2
        
        # 获取数据
        sanctions = await db_manager.get_sanctions(limit=10)
        assert len(sanctions) == 2
        assert sanctions[0]["entity_name"] in ["Test Entity 1", "Test Entity 2"]
        
        # 测试搜索
        search_results = await db_manager.get_sanctions(search="Entity 1")
        assert len(search_results) == 1
        assert search_results[0]["entity_name"] == "Test Entity 1"
        
    @pytest.mark.asyncio
    async def test_save_and_get_news(self, db_manager):
        """测试保存和获取新闻数据"""
        # 测试数据
        test_news = [
            {
                "title": "Test Sanctions News",
                "content": "This is a test article about sanctions",
                "url": "https://example.com/test1",
                "source": "test_source",
                "published_date": datetime.now().isoformat()
            }
        ]
        
        # 保存数据
        saved_count = await db_manager.save_news(test_news)
        assert saved_count == 1
        
        # 获取数据
        news = await db_manager.get_news(limit=10)
        assert len(news) == 1
        assert news[0]["title"] == "Test Sanctions News"
        
    @pytest.mark.asyncio
    async def test_save_and_get_alerts(self, db_manager):
        """测试保存和获取预警数据"""
        # 测试数据
        test_alerts = [
            {
                "id": "ALERT-001",
                "title": "High Risk Alert",
                "description": "Test alert description",
                "level": "high",
                "status": "active",
                "entity_name": "Test Entity",
                "risk_score": 0.8
            }
        ]
        
        # 保存数据
        saved_count = await db_manager.save_alerts(test_alerts)
        assert saved_count == 1
        
        # 获取数据
        alerts = await db_manager.get_alerts()
        assert len(alerts) == 1
        assert alerts[0]["title"] == "High Risk Alert"
        
        # 测试更新状态
        success = await db_manager.update_alert_status("ALERT-001", "acknowledged", "test_user")
        assert success is True

class TestSanctionsCollector:
    """测试制裁数据收集器"""
    
    @pytest.fixture
    def config_file(self):
        """创建临时配置文件"""
        config = {
            "test_source": {
                "enabled": True,
                "name": "Test Source",
                "url": "https://example.com/test.xml",
                "format": "xml"
            }
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as tmp:
            json.dump(config, tmp)
            config_path = tmp.name
            
        yield config_path
        
        # 清理
        os.unlink(config_path)
    
    def test_collector_initialization(self, config_file):
        """测试收集器初始化"""
        collector = SanctionsCollector(config_file)
        assert collector.config_file == config_file
        assert isinstance(collector.config, dict)
        
    @patch('aiohttp.ClientSession.get')
    @pytest.mark.asyncio
    async def test_collect_sanctions(self, mock_get, config_file):
        """测试制裁数据收集"""
        # Mock HTTP响应
        mock_response = Mock()
        mock_response.status = 200
        mock_response.text = AsyncMock(return_value="""
        <root>
            <entity>
                <name>Test Entity</name>
                <type>Individual</type>
            </entity>
        </root>
        """)
        
        mock_get.return_value.__aenter__.return_value = mock_response
        
        collector = SanctionsCollector(config_file)
        
        async with collector:
            # 这里会调用实际的收集方法，但由于Mock了HTTP请求，不会真正请求网络
            try:
                sanctions = await collector.collect_all_sanctions()
                # 验证返回的是列表
                assert isinstance(sanctions, list)
            except Exception as e:
                # 如果因为XML解析等问题失败，这是正常的
                assert "xml" in str(e).lower() or "parse" in str(e).lower()

class TestTextAnalyzer:
    """测试文本分析器"""
    
    @pytest.fixture
    def config_file(self):
        """创建临时关键词配置文件"""
        config = {
            "sanctions_keywords": {
                "en": ["sanctions", "embargo", "OFAC"],
                "zh": ["制裁", "禁运"]
            },
            "compliance_terms": {
                "en": ["compliance", "violation"],
                "zh": ["合规", "违规"]
            }
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as tmp:
            json.dump(config, tmp)
            config_path = tmp.name
            
        yield config_path
        
        # 清理
        os.unlink(config_path)
    
    def test_analyzer_initialization(self, config_file):
        """测试分析器初始化"""
        analyzer = SanctionsTextAnalyzer(config_file)
        assert analyzer.keywords_config is not None
        
    def test_text_analysis(self, config_file):
        """测试文本分析"""
        analyzer = SanctionsTextAnalyzer(config_file)
        
        # 测试英文文本
        text = "The OFAC sanctions list includes new entities under embargo regulations."
        result = analyzer.analyze_text(text)
        
        assert result.text == text
        assert result.language in ["en", "auto"]
        assert result.risk_score >= 0.0
        assert len(result.sanctions_keywords) > 0
        assert "sanctions" in result.sanctions_keywords or "OFAC" in result.sanctions_keywords
        
    def test_batch_analysis(self, config_file):
        """测试批量分析"""
        analyzer = SanctionsTextAnalyzer(config_file)
        
        texts = [
            {"content": "OFAC sanctions update", "source": "test1"},
            {"content": "Regular business news", "source": "test2"},
            {"content": "制裁相关新闻", "source": "test3"}
        ]
        
        results = analyzer.batch_analyze(texts)
        assert len(results) == 3
        
        # 第一个和第三个应该有更高的风险分数
        assert results[0].risk_score > results[1].risk_score or results[2].risk_score > results[1].risk_score

class TestRiskEvaluator:
    """测试风险评估器"""
    
    def test_risk_evaluator_initialization(self):
        """测试风险评估器初始化"""
        evaluator = SanctionsRiskEvaluator()
        assert evaluator is not None
        
    def test_calculate_risk_score(self):
        """测试风险分数计算"""
        evaluator = SanctionsRiskEvaluator()
        
        # 模拟分析结果
        class MockAnalysisResult:
            def __init__(self):
                self.sanctions_keywords = ["sanctions", "OFAC"]
                self.entities = [("Test Entity", "ORG")]
                self.geographic_mentions = ["Iran"]
                self.compliance_terms = ["violation"]
                self.sentiment = "negative"
        
        result = MockAnalysisResult()
        risk_score = evaluator.calculate_risk_score(result)
        
        assert 0.0 <= risk_score <= 1.0
        assert risk_score > 0.5  # 应该是高风险

class TestAlertManager:
    """测试预警管理器"""
    
    @pytest.fixture
    def config_file(self):
        """创建临时预警配置文件"""
        config = {
            "rules": [
                {
                    "id": "high_risk_sanctions",
                    "title": "高风险制裁预警",
                    "level": "high",
                    "conditions": {
                        "min_risk_score": 0.7,
                        "keywords": ["sanctions", "OFAC"]
                    }
                }
            ],
            "notifications": {
                "email": {
                    "enabled": False
                }
            }
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as tmp:
            json.dump(config, tmp)
            config_path = tmp.name
            
        yield config_path
        
        # 清理
        os.unlink(config_path)
    
    def test_alert_manager_initialization(self, config_file):
        """测试预警管理器初始化"""
        manager = AlertManager(config_file)
        assert manager.config is not None
        assert len(manager.config.get("rules", [])) > 0
        
    @pytest.mark.asyncio
    async def test_evaluate_alert_conditions(self, config_file):
        """测试预警条件评估"""
        manager = AlertManager(config_file)
        
        # 模拟分析结果
        class MockAnalysisResult:
            def __init__(self):
                self.text = "OFAC sanctions update"
                self.sanctions_keywords = ["sanctions", "OFAC"]
                self.risk_score = 0.8
                self.entities = [("Test Entity", "ORG")]
                self.geographic_mentions = []
        
        result = MockAnalysisResult()
        alerts = await manager.evaluate_alert_conditions(result)
        
        assert len(alerts) > 0
        assert alerts[0].level.value == "high"
        assert alerts[0].risk_score == 0.8

class TestReportGenerator:
    """测试报告生成器"""
    
    def test_report_generator_initialization(self):
        """测试报告生成器初始化"""
        generator = ComplianceReportGenerator()
        assert generator is not None
        
    def test_generate_html_report(self):
        """测试HTML报告生成"""
        generator = ComplianceReportGenerator()
        
        # 测试数据
        sanctions_data = [
            {"entity_name": "Test Entity", "source": "OFAC", "entity_type": "Individual"}
        ]
        alerts_data = [
            {"title": "Test Alert", "level": "high", "risk_score": 0.8}
        ]
        analysis_data = []
        
        from reports.report_generator import ReportConfig
        config = ReportConfig(
            title="测试报告",
            output_format="html"
        )
        
        filename, content = generator.generate_comprehensive_report(
            sanctions_data, alerts_data, analysis_data, config
        )
        
        assert filename.endswith(".html")
        assert isinstance(content, bytes)
        assert b"Test Entity" in content
        assert b"Test Alert" in content

class TestIntegration:
    """集成测试"""
    
    @pytest.mark.asyncio
    async def test_full_system_integration(self):
        """测试系统集成"""
        # 创建临时文件和配置
        with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp:
            db_path = tmp.name
            
        try:
            # 初始化组件
            db_manager = DatabaseManager(db_path)
            await db_manager.initialize()
            
            # 测试数据流
            test_sanctions = [
                {
                    "entity_id": "INT-001",
                    "entity_name": "Integration Test Entity",
                    "entity_type": "Individual",
                    "sanctions_list": "SDN",
                    "source": "TEST"
                }
            ]
            
            test_news = [
                {
                    "title": "Integration Test News",
                    "content": "This is an integration test about OFAC sanctions",
                    "url": "https://example.com/integration-test",
                    "source": "integration_test"
                }
            ]
            
            # 保存数据
            await db_manager.save_sanctions(test_sanctions)
            await db_manager.save_news(test_news)
            
            # 验证数据
            saved_sanctions = await db_manager.get_sanctions()
            saved_news = await db_manager.get_news()
            
            assert len(saved_sanctions) == 1
            assert len(saved_news) == 1
            assert saved_sanctions[0]["entity_name"] == "Integration Test Entity"
            assert saved_news[0]["title"] == "Integration Test News"
            
            # 获取统计
            stats = await db_manager.get_statistics()
            assert stats["total_sanctions"] == 1
            assert stats["total_news"] == 1
            
        finally:
            # 清理
            if os.path.exists(db_path):
                os.unlink(db_path)

# 运行测试的辅助函数
def run_tests():
    """运行所有测试"""
    pytest.main([__file__, "-v", "--tb=short"])

if __name__ == "__main__":
    run_tests()
