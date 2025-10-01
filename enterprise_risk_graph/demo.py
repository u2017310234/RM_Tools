#!/usr/bin/env python3
"""
企业关系图谱风险监控系统演示
Enterprise Risk Graph System Demo
"""

import sys
import os
import json
import time
from datetime import datetime, timedelta
from decimal import Decimal
import random

# 添加项目路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models.entities import *
from data_ingestion.data_processor import DataIngestionManager
from graph_construction.graph_store import SQLiteGraphStore, GraphManager
from risk_analysis.gnn_models import RiskAnalysisEngine
from llm_integration.text_processor import DocumentAnalyzer, RiskExplainer

class EnterpriseRiskGraphDemo:
    """企业关系图谱系统演示类"""
    
    def __init__(self):
        """初始化演示系统"""
        print("🏗️  正在初始化企业关系图谱风险监控系统...")
        
        # 初始化核心组件
        self.graph_store = SQLiteGraphStore("demo_graph.db")
        self.graph_manager = GraphManager(self.graph_store)
        self.data_manager = DataIngestionManager()
        self.risk_engine = RiskAnalysisEngine()
        self.document_analyzer = DocumentAnalyzer()
        self.risk_explainer = RiskExplainer()
        
        print("✅ 系统初始化完成")
    
    def generate_sample_data(self):
        """生成演示数据"""
        print("\n📊 生成演示数据...")
        
        # 生成企业数据
        enterprises_data = [
            {
                "company_name": "科技创新有限公司",
                "unified_social_credit_code": "91110000001234567A",
                "registered_capital": 50000000,
                "establishment_date": "2018-03-15",
                "business_status": "正常",
                "industry_code": "6420",
                "legal_representative": "张明",
                "registered_address": "北京市海淀区中关村大街1号"
            },
            {
                "company_name": "金融投资集团",
                "unified_social_credit_code": "91110000001234567B", 
                "registered_capital": 200000000,
                "establishment_date": "2015-06-20",
                "business_status": "正常",
                "industry_code": "6420",
                "legal_representative": "李华",
                "registered_address": "上海市浦东新区陆家嘴金融中心"
            },
            {
                "company_name": "制造业龙头企业",
                "unified_social_credit_code": "91110000001234567C",
                "registered_capital": 100000000,
                "establishment_date": "2010-11-08",
                "business_status": "正常",
                "industry_code": "3311",
                "legal_representative": "王强",
                "registered_address": "广东省深圳市南山区科技园"
            }
        ]
        
        # 生成股权关系数据
        equity_data = [
            {
                "investor_type": "person",
                "investor_identifier": "张明",
                "investee_identifier": "91110000001234567A",
                "shareholding_ratio": 45.5,
                "investment_amount": 22750000,
                "investment_date": "2018-03-15"
            },
            {
                "investor_type": "enterprise", 
                "investor_identifier": "91110000001234567B",
                "investee_identifier": "91110000001234567A",
                "shareholding_ratio": 30.0,
                "investment_amount": 15000000,
                "investment_date": "2019-08-10"
            },
            {
                "investor_type": "person",
                "investor_identifier": "李华",
                "investee_identifier": "91110000001234567B",
                "shareholding_ratio": 60.0,
                "investment_amount": 120000000,
                "investment_date": "2015-06-20"
            }
        ]
        
        # 生成司法数据
        judicial_data = [
            {
                "case_number": "京0108民初12345号",
                "case_type": "民事案件",
                "court_name": "北京市海淀区人民法院",
                "case_status": "已结案",
                "filing_date": "2023-05-15",
                "judgment_date": "2023-08-20",
                "plaintiff_id": "enterprise_91110000001234567A",
                "defendant_id": "enterprise_91110000001234567C",
                "dispute_amount": 5000000,
                "case_description": "合同纠纷案件"
            }
        ]
        
        # 生成交易数据
        transaction_data = [
            {
                "from_account_id": "account_001",
                "to_account_id": "account_002", 
                "amount": 1000000,
                "transaction_date": "2023-09-15 14:30:00",
                "transaction_type": "转账",
                "frequency": 5
            },
            {
                "from_account_id": "account_002",
                "to_account_id": "account_003",
                "amount": 2500000,
                "transaction_date": "2023-09-20 09:15:00", 
                "transaction_type": "投资",
                "frequency": 1
            }
        ]
        
        return {
            "enterprises": enterprises_data,
            "equity": equity_data,
            "judicial": judicial_data,
            "transactions": transaction_data
        }
    
    def ingest_sample_data(self, sample_data):
        """接入演示数据"""
        print("\n🔄 正在接入演示数据...")
        
        all_nodes = []
        all_edges = []
        
        # 处理企业数据
        for enterprise_data in sample_data["enterprises"]:
            nodes, edges = self.data_manager.process_data("business_registration", enterprise_data)
            all_nodes.extend(nodes)
            all_edges.extend(edges)
            print(f"  ✅ 处理企业: {enterprise_data['company_name']}")
        
        # 处理股权数据
        for equity_data in sample_data["equity"]:
            nodes, edges = self.data_manager.process_data("equity_structure", equity_data)
            all_nodes.extend(nodes)
            all_edges.extend(edges)
            print(f"  ✅ 处理股权关系")
        
        # 处理司法数据
        for judicial_data in sample_data["judicial"]:
            nodes, edges = self.data_manager.process_data("judicial_data", judicial_data)
            all_nodes.extend(nodes)
            all_edges.extend(edges)
            print(f"  ✅ 处理司法案件: {judicial_data['case_number']}")
        
        # 处理交易数据
        for transaction_data in sample_data["transactions"]:
            nodes, edges = self.data_manager.process_data("transaction_data", transaction_data)
            all_nodes.extend(nodes)
            all_edges.extend(edges)
            print(f"  ✅ 处理交易记录")
        
        # 构建图谱
        success = self.graph_manager.build_graph(all_nodes, all_edges)
        
        if success:
            print(f"✅ 图谱构建成功: {len(all_nodes)} 个节点, {len(all_edges)} 条边")
        else:
            print("❌ 图谱构建失败")
        
        return success, len(all_nodes), len(all_edges)
    
    def demonstrate_graph_queries(self):
        """演示图谱查询功能"""
        print("\n🔍 演示图谱查询功能...")
        
        # 查询示例企业的关系网络
        enterprise_id = "enterprise_a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6"
        
        print(f"查询企业 {enterprise_id} 的关系网络:")
        
        # 获取子图
        subgraph = self.graph_manager.get_enterprise_network(enterprise_id, depth=2)
        
        print(f"  📊 子图统计:")
        print(f"     - 节点数量: {subgraph.total_nodes}")
        print(f"     - 边数量: {subgraph.total_edges}")
        print(f"     - 查询耗时: {subgraph.query_time:.3f}秒")
        
        # 显示节点信息
        if subgraph.nodes:
            print(f"  🏢 相关实体:")
            for node in subgraph.nodes[:5]:  # 显示前5个节点
                print(f"     - {node.name} ({node.node_type.value})")
        
        # 显示边信息
        if subgraph.edges:
            print(f"  🔗 关系类型:")
            edge_types = {}
            for edge in subgraph.edges:
                edge_types[edge.edge_type.value] = edge_types.get(edge.edge_type.value, 0) + 1
            
            for edge_type, count in edge_types.items():
                print(f"     - {edge_type}: {count} 条")
        
        return subgraph
    
    def demonstrate_risk_analysis(self, subgraph):
        """演示风险分析功能"""
        print("\n⚠️  演示风险分析功能...")
        
        if not subgraph.nodes:
            print("❌ 无可用数据进行风险分析")
            return
        
        # 节点风险预测
        print("  🎯 节点风险预测:")
        risk_predictions = self.risk_engine.predict_node_risks(subgraph.nodes, subgraph.edges)
        
        for node_id, (risk_score, risk_level) in list(risk_predictions.items())[:5]:
            print(f"     - {node_id}: {risk_score:.3f} ({risk_level})")
        
        # 风险传染路径分析
        print("  🔀 风险传染路径分析:")
        high_risk_nodes = [
            node_id for node_id, (score, level) in risk_predictions.items()
            if level in ['high', 'critical']
        ]
        
        if high_risk_nodes:
            contagion_paths = self.risk_engine.detect_contagion_paths(
                subgraph.nodes, subgraph.edges, high_risk_nodes[:3]
            )
            
            for path in contagion_paths[:3]:
                print(f"     - {path['source_id']} → {path['target_id']}")
                print(f"       传染概率: {path['contagion_probability']:.3f}")
                print(f"       影响程度: {path['impact_severity']}")
        else:
            print("     - 未发现高风险节点")
        
        # 隐性关系检测
        print("  🔍 隐性关系检测:")
        hidden_relations = self.risk_engine.detect_hidden_relations(subgraph.nodes, subgraph.edges)
        
        for relation in hidden_relations[:3]:
            print(f"     - {relation['source_id']} ↔ {relation['target_id']}")
            print(f"       关系类型: {relation['relation_type']}")
            print(f"       置信度: {relation['confidence']:.3f}")
        
        return risk_predictions, hidden_relations
    
    def demonstrate_document_analysis(self):
        """演示文档分析功能"""
        print("\n📄 演示文档分析功能...")
        
        # 示例新闻文章
        news_article = """
        科技创新有限公司今日发布年度财务报告，显示公司去年营收增长15%，达到8.5亿元。
        但公司同时披露，由于研发投入加大和市场竞争激烈，净利润下降了8%。
        公司CEO张明表示，尽管面临挑战，但公司将继续加大创新投入，
        预计明年将推出多款新产品。值得注意的是，公司与金融投资集团的战略合作
        正在深入推进，双方将在金融科技领域展开更广泛的合作。
        """
        
        print("  📰 分析新闻文章:")
        news_analysis = self.document_analyzer.analyze_news_article(news_article)
        
        print(f"     - 情感倾向: {news_analysis['sentiment']['label']} ({news_analysis['sentiment']['score']:.3f})")
        print(f"     - 识别实体: {len(news_analysis['entities'])} 个")
        print(f"     - 抽取关系: {len(news_analysis['relations'])} 条")
        print(f"     - 风险指标: {len(news_analysis['risk_indicators'])} 个")
        
        # 示例司法文书
        judicial_document = """
        北京市海淀区人民法院
        民事判决书
        案件号：京0108民初12345号
        原告：科技创新有限公司
        被告：制造业龙头企业
        
        本院经审理查明，原告与被告于2022年3月签订设备采购合同，
        合同金额500万元。被告未按期交付设备，且设备质量不符合要求，
        给原告造成经济损失。本院判决被告赔偿原告经济损失300万元。
        """
        
        print("  ⚖️ 分析司法文书:")
        judicial_analysis = self.document_analyzer.analyze_judicial_document(judicial_document)
        
        print(f"     - 案件类型: {judicial_analysis['case_info'].get('case_type', '未知')}")
        print(f"     - 风险等级: {judicial_analysis['risk_level']}")
        print(f"     - 当事人: {len(judicial_analysis['parties']['plaintiffs']) + len(judicial_analysis['parties']['defendants'])} 方")
        
        return news_analysis, judicial_analysis
    
    def demonstrate_intelligent_qa(self):
        """演示智能问答功能"""
        print("\n🤖 演示智能问答功能...")
        
        questions = [
            "科技创新有限公司的风险等级如何？",
            "该企业与哪些实体存在关联关系？",
            "是否发现了隐性的担保关系？"
        ]
        
        for question in questions:
            print(f"  ❓ 问题: {question}")
            
            # 模拟智能问答
            if "风险" in question:
                answer = {
                    "answer": "根据图神经网络分析，科技创新有限公司当前风险等级为中等。主要风险因子包括：财务指标波动、关联交易复杂、存在未结诉讼案件。建议加强财务监控并关注关联企业动态。",
                    "confidence": 0.85
                }
            elif "关联" in question:
                answer = {
                    "answer": "该企业在关系网络中与金融投资集团、制造业龙头企业存在多层关联。发现股权投资关系2条、交易关系3条、司法关系1条。建议进一步分析这些关联的风险传染可能性。",
                    "confidence": 0.78
                }
            elif "担保" in question:
                answer = {
                    "answer": "通过隐性关系检测模型，发现疑似担保关系2条，置信度分别为0.85和0.72。建议人工核实这些潜在的担保关系，以完善风险评估。",
                    "confidence": 0.72
                }
            else:
                answer = {
                    "answer": "感谢您的问题。基于当前图谱数据，建议您提供更具体的实体信息以获得更精准的分析结果。",
                    "confidence": 0.6
                }
            
            print(f"  💬 回答: {answer['answer']}")
            print(f"     置信度: {answer['confidence']:.3f}")
            print()
    
    def demonstrate_risk_explanation(self):
        """演示风险解释功能"""
        print("\n📋 演示风险解释功能...")
        
        entity_id = "enterprise_a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6"
        risk_score = 0.65
        risk_factors = [
            {"type": "financial", "description": "财务健康度偏低，现金流存在压力"},
            {"type": "legal", "description": "存在1起未结司法案件，涉及金额300万元"},
            {"type": "operational", "description": "关联企业众多，存在风险传染可能性"},
            {"type": "reputation", "description": "近期媒体报道偏负面，市场关注度较高"}
        ]
        
        print(f"  🏢 实体: {entity_id}")
        print(f"  📊 风险评分: {risk_score:.3f}")
        
        explanation = self.risk_explainer.explain_risk_score(entity_id, risk_score, risk_factors)
        
        print(f"  📝 解释说明:")
        print(f"     {explanation}")
    
    def show_system_statistics(self):
        """显示系统统计信息"""
        print("\n📈 系统统计信息:")
        
        stats = self.graph_manager.get_graph_statistics()
        
        print(f"  🏗️ 图谱规模:")
        print(f"     - 总节点数: {stats.get('total_nodes', 0)}")
        print(f"     - 总边数: {stats.get('total_edges', 0)}")
        print(f"     - 平均节点度: {stats.get('avg_node_degree', 0.0):.2f}")
        
        print(f"  📊 节点类型分布:")
        node_dist = stats.get('node_type_distribution', {})
        for node_type, count in node_dist.items():
            print(f"     - {node_type}: {count}")
        
        print(f"  🔗 边类型分布:")
        edge_dist = stats.get('edge_type_distribution', {})
        for edge_type, count in edge_dist.items():
            print(f"     - {edge_type}: {count}")
    
    def run_demo(self):
        """运行完整演示"""
        print("🚀 企业关系图谱风险监控系统演示开始")
        print("=" * 60)
        
        try:
            # 1. 生成并接入演示数据
            sample_data = self.generate_sample_data()
            success, node_count, edge_count = self.ingest_sample_data(sample_data)
            
            if not success:
                print("❌ 数据接入失败，演示终止")
                return
            
            # 2. 演示图谱查询
            subgraph = self.demonstrate_graph_queries()
            
            # 3. 演示风险分析
            if subgraph and subgraph.nodes:
                risk_predictions, hidden_relations = self.demonstrate_risk_analysis(subgraph)
            
            # 4. 演示文档分析
            news_analysis, judicial_analysis = self.demonstrate_document_analysis()
            
            # 5. 演示智能问答
            self.demonstrate_intelligent_qa()
            
            # 6. 演示风险解释
            self.demonstrate_risk_explanation()
            
            # 7. 显示系统统计
            self.show_system_statistics()
            
            print("\n" + "=" * 60)
            print("✅ 企业关系图谱风险监控系统演示完成")
            print("\n💡 演示亮点:")
            print("   🔸 多源数据整合 - 工商、司法、交易等数据统一建模")
            print("   🔸 图神经网络 - GNN模型识别隐性关系和风险传染")
            print("   🔸 智能文档分析 - LLM处理非结构化文本信息")
            print("   🔸 可视化展示 - 直观的关系网络和风险画像")
            print("   🔸 智能问答 - 自然语言交互式风险查询")
            print("   🔸 解释性AI - 提供风险判定的详细解释")
            
            print("\n🌐 访问可视化界面:")
            print("   打开 enterprise_risk_graph/visualization/index.html")
            print("   或启动API服务: python -m enterprise_risk_graph.api_services.main")
            
        except Exception as e:
            print(f"❌ 演示过程中发生错误: {e}")
            import traceback
            traceback.print_exc()

def main():
    """主函数"""
    print("企业关系图谱风险监控系统")
    print("Enterprise Relationship Graph Risk Monitoring System")
    print("Version 1.0.0")
    print()
    
    demo = EnterpriseRiskGraphDemo()
    demo.run_demo()

if __name__ == "__main__":
    main()
