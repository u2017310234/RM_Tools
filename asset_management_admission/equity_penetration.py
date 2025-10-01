"""
股权穿透与关联图谱模块
实现智能化股权结构分析和关联关系识别
"""

import json
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple
import networkx as nx
from dataclasses import dataclass
import re

@dataclass
class EntityNode:
    """实体节点类"""
    id: str
    name: str
    entity_type: str  # 'company', 'person', 'fund', 'government'
    registered_capital: Optional[float] = None
    establishment_date: Optional[str] = None
    legal_representative: Optional[str] = None
    unified_credit_code: Optional[str] = None
    address: Optional[str] = None
    status: str = 'active'

@dataclass
class EquityRelation:
    """股权关系类"""
    from_entity: str
    to_entity: str
    shareholding_ratio: float
    investment_amount: Optional[float] = None
    investment_date: Optional[str] = None
    relation_type: str = 'direct'  # 'direct', 'indirect', 'cross'

class EquityPenetrationAnalyzer:
    """
    股权穿透分析器
    """
    
    def __init__(self):
        """初始化股权穿透分析器"""
        self.entities = {}  # 存储实体信息
        self.relations = []  # 存储股权关系
        self.graph = nx.DiGraph()  # 有向图存储股权结构
        self.ultimate_controllers = {}  # 最终控制人
        self.related_entities = {}  # 关联实体
        
    def add_entity(self, entity: EntityNode):
        """添加实体节点"""
        self.entities[entity.id] = entity
        self.graph.add_node(entity.id, **entity.__dict__)
        
    def add_relation(self, relation: EquityRelation):
        """添加股权关系"""
        self.relations.append(relation)
        self.graph.add_edge(
            relation.from_entity, 
            relation.to_entity,
            weight=relation.shareholding_ratio,
            amount=relation.investment_amount,
            date=relation.investment_date,
            type=relation.relation_type
        )
        
    def build_equity_structure(self, company_name: str, depth: int = 5) -> Dict[str, Any]:
        """
        构建股权穿透结构
        
        :param company_name: 目标公司名称
        :param depth: 穿透深度
        :return: 股权结构数据
        """
        print(f"正在构建 '{company_name}' 的股权穿透结构...")
        
        # 模拟从外部数据源获取股权数据
        self._simulate_fetch_equity_data(company_name)
        
        # 分析股权结构
        structure = {
            'target_company': company_name,
            'analysis_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'total_entities': len(self.entities),
            'total_relations': len(self.relations),
            'layers': self._analyze_layers(company_name, depth),
            'ultimate_controllers': self._find_ultimate_controllers(company_name),
            'cross_holdings': self._detect_cross_holdings(),
            'control_chains': self._trace_control_chains(company_name)
        }
        
        print(f"股权结构分析完成，共发现 {structure['total_entities']} 个实体")
        return structure
        
    def _simulate_fetch_equity_data(self, company_name: str):
        """模拟从外部数据源获取股权数据"""
        # 目标公司
        target_company = EntityNode(
            id=f"comp_{company_name}",
            name=company_name,
            entity_type='company',
            registered_capital=10000000,
            establishment_date='2020-01-01',
            legal_representative='张三',
            unified_credit_code='91110000000000001X',
            address='北京市朝阳区xxx街道'
        )
        self.add_entity(target_company)
        
        # 股东1 - 自然人
        person1 = EntityNode(
            id='person_zhangsan',
            name='张三',
            entity_type='person',
            address='北京市海淀区xxx小区'
        )
        self.add_entity(person1)
        
        # 股东2 - 投资公司
        investor_company = EntityNode(
            id='comp_investor',
            name='某某投资有限公司',
            entity_type='company',
            registered_capital=50000000,
            establishment_date='2018-05-01',
            legal_representative='李四',
            unified_credit_code='91110000000000002X',
            address='上海市浦东新区xxx大厦'
        )
        self.add_entity(investor_company)
        
        # 投资公司的股东 - 基金
        fund = EntityNode(
            id='fund_venture',
            name='某某创投基金',
            entity_type='fund',
            registered_capital=200000000,
            establishment_date='2015-03-01',
            address='深圳市南山区xxx中心'
        )
        self.add_entity(fund)
        
        # 基金的LP - 国资
        government = EntityNode(
            id='gov_fund',
            name='某某国有资本投资公司',
            entity_type='government',
            registered_capital=1000000000,
            establishment_date='2010-01-01',
            address='北京市西城区xxx路'
        )
        self.add_entity(government)
        
        # 添加股权关系
        relations = [
            EquityRelation('person_zhangsan', f'comp_{company_name}', 51.0, 5100000),
            EquityRelation('comp_investor', f'comp_{company_name}', 49.0, 4900000),
            EquityRelation('fund_venture', 'comp_investor', 80.0, 40000000),
            EquityRelation('person_zhangsan', 'comp_investor', 20.0, 10000000),
            EquityRelation('gov_fund', 'fund_venture', 60.0, 120000000),
            EquityRelation('person_lisi', 'fund_venture', 40.0, 80000000)
        ]
        
        # 添加基金LP - 自然人
        person2 = EntityNode(
            id='person_lisi',
            name='李四',
            entity_type='person',
            address='广州市天河区xxx公寓'
        )
        self.add_entity(person2)
        
        for relation in relations:
            self.add_relation(relation)
            
    def _analyze_layers(self, company_name: str, max_depth: int) -> List[Dict[str, Any]]:
        """分析股权层级结构"""
        target_id = f"comp_{company_name}"
        layers = []
        
        for depth in range(max_depth):
            layer_entities = []
            
            # 获取当前层级的所有节点
            if depth == 0:
                # 第0层是目标公司本身
                layer_entities = [target_id]
            else:
                # 获取上一层所有节点的股东
                prev_layer = layers[depth - 1]['entities'] if layers else [target_id]
                for entity_id in prev_layer:
                    # 找到该实体的所有股东
                    shareholders = [pred for pred in self.graph.predecessors(entity_id)]
                    layer_entities.extend(shareholders)
                    
            # 去重
            layer_entities = list(set(layer_entities))
            
            if not layer_entities:
                break
                
            # 构建层级信息
            layer_info = {
                'level': depth,
                'entities': layer_entities,
                'entity_details': [self.entities[eid].__dict__ for eid in layer_entities if eid in self.entities],
                'relations': []
            }
            
            # 获取这一层的关系
            for entity_id in layer_entities:
                for successor in self.graph.successors(entity_id):
                    if successor in [e for layer in layers for e in layer.get('entities', [])] or successor == target_id:
                        edge_data = self.graph[entity_id][successor]
                        layer_info['relations'].append({
                            'from': entity_id,
                            'to': successor,
                            'from_name': self.entities[entity_id].name if entity_id in self.entities else entity_id,
                            'to_name': self.entities[successor].name if successor in self.entities else successor,
                            'shareholding_ratio': edge_data.get('weight', 0),
                            'investment_amount': edge_data.get('amount')
                        })
                        
            layers.append(layer_info)
            
        return layers
        
    def _find_ultimate_controllers(self, company_name: str) -> List[Dict[str, Any]]:
        """寻找最终控制人"""
        target_id = f"comp_{company_name}"
        ultimate_controllers = []
        
        # 使用深度优先搜索找到所有路径的终点
        def dfs_ultimate(node_id, path, ratio):
            predecessors = list(self.graph.predecessors(node_id))
            
            if not predecessors:
                # 没有股东，说明是最终控制人
                entity = self.entities.get(node_id)
                if entity:
                    ultimate_controllers.append({
                        'controller_id': node_id,
                        'controller_name': entity.name,
                        'controller_type': entity.entity_type,
                        'control_path': path + [node_id],
                        'ultimate_ratio': ratio,
                        'control_chain_length': len(path)
                    })
                return
                
            for pred in predecessors:
                edge_data = self.graph[pred][node_id]
                new_ratio = ratio * (edge_data.get('weight', 0) / 100)
                dfs_ultimate(pred, path + [node_id], new_ratio)
                
        dfs_ultimate(target_id, [], 1.0)
        
        # 按控制比例排序
        ultimate_controllers.sort(key=lambda x: x['ultimate_ratio'], reverse=True)
        
        return ultimate_controllers
        
    def _detect_cross_holdings(self) -> List[Dict[str, Any]]:
        """检测交叉持股"""
        cross_holdings = []
        
        # 查找图中的环路
        try:
            cycles = list(nx.simple_cycles(self.graph))
            for cycle in cycles:
                if len(cycle) > 1:
                    # 构建交叉持股信息
                    cross_holding = {
                        'entities': cycle,
                        'entity_names': [self.entities[eid].name for eid in cycle if eid in self.entities],
                        'cycle_length': len(cycle),
                        'relations': []
                    }
                    
                    # 获取环路中的关系
                    for i in range(len(cycle)):
                        from_entity = cycle[i]
                        to_entity = cycle[(i + 1) % len(cycle)]
                        
                        if self.graph.has_edge(from_entity, to_entity):
                            edge_data = self.graph[from_entity][to_entity]
                            cross_holding['relations'].append({
                                'from': from_entity,
                                'to': to_entity,
                                'ratio': edge_data.get('weight', 0)
                            })
                            
                    cross_holdings.append(cross_holding)
                    
        except Exception as e:
            print(f"交叉持股检测出错: {e}")
            
        return cross_holdings
        
    def _trace_control_chains(self, company_name: str) -> List[Dict[str, Any]]:
        """追踪控制链条"""
        target_id = f"comp_{company_name}"
        control_chains = []
        
        def trace_chain(node_id, chain, total_ratio):
            predecessors = list(self.graph.predecessors(node_id))
            
            if not predecessors:
                # 到达终点
                if len(chain) > 1:  # 至少有一层控制关系
                    control_chains.append({
                        'chain': chain,
                        'chain_names': [self.entities[eid].name for eid in chain if eid in self.entities],
                        'total_control_ratio': total_ratio,
                        'chain_length': len(chain) - 1,
                        'ultimate_controller': chain[0]
                    })
                return
                
            for pred in predecessors:
                edge_data = self.graph[pred][node_id]
                ratio = edge_data.get('weight', 0) / 100
                new_total_ratio = total_ratio * ratio
                
                trace_chain(pred, [pred] + chain, new_total_ratio)
                
        trace_chain(target_id, [target_id], 1.0)
        
        # 按控制比例排序
        control_chains.sort(key=lambda x: x['total_control_ratio'], reverse=True)
        
        return control_chains

class RelatedPartyAnalyzer:
    """
    关联方分析器
    """
    
    def __init__(self):
        """初始化关联方分析器"""
        self.entities = {}
        self.relationships = []
        self.similarity_threshold = 0.8
        
    def add_entity_info(self, entity_id: str, entity_info: Dict[str, Any]):
        """添加实体信息"""
        self.entities[entity_id] = entity_info
        
    def detect_related_parties(self, target_entity_id: str) -> Dict[str, Any]:
        """
        检测关联方
        
        :param target_entity_id: 目标实体ID
        :return: 关联方分析结果
        """
        print(f"正在分析实体 '{target_entity_id}' 的关联方...")
        
        related_analysis = {
            'target_entity': target_entity_id,
            'analysis_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'related_parties': [],
            'relationship_types': {
                'personnel_overlap': [],
                'address_similarity': [],
                'business_relationship': [],
                'equity_relationship': []
            }
        }
        
        target_info = self.entities.get(target_entity_id, {})
        
        for entity_id, entity_info in self.entities.items():
            if entity_id == target_entity_id:
                continue
                
            # 检测各种关联关系
            relationships = self._analyze_relationships(target_info, entity_info)
            
            if relationships:
                related_party = {
                    'entity_id': entity_id,
                    'entity_name': entity_info.get('name', ''),
                    'relationships': relationships,
                    'risk_level': self._calculate_risk_level(relationships)
                }
                
                related_analysis['related_parties'].append(related_party)
                
                # 按类型分类
                for rel in relationships:
                    rel_type = rel['type']
                    if rel_type in related_analysis['relationship_types']:
                        related_analysis['relationship_types'][rel_type].append({
                            'entity_id': entity_id,
                            'entity_name': entity_info.get('name', ''),
                            'detail': rel
                        })
                        
        print(f"关联方分析完成，发现 {len(related_analysis['related_parties'])} 个关联方")
        return related_analysis
        
    def _analyze_relationships(self, entity1: Dict[str, Any], entity2: Dict[str, Any]) -> List[Dict[str, Any]]:
        """分析两个实体之间的关联关系"""
        relationships = []
        
        # 1. 人员重叠检测
        personnel_overlap = self._check_personnel_overlap(entity1, entity2)
        if personnel_overlap:
            relationships.append(personnel_overlap)
            
        # 2. 地址相似性检测
        address_similarity = self._check_address_similarity(entity1, entity2)
        if address_similarity:
            relationships.append(address_similarity)
            
        # 3. 业务关系检测
        business_relationship = self._check_business_relationship(entity1, entity2)
        if business_relationship:
            relationships.append(business_relationship)
            
        return relationships
        
    def _check_personnel_overlap(self, entity1: Dict[str, Any], entity2: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """检查人员重叠"""
        # 获取关键人员信息
        entity1_personnel = set()
        entity2_personnel = set()
        
        # 法定代表人
        if entity1.get('legal_representative'):
            entity1_personnel.add(entity1['legal_representative'])
        if entity2.get('legal_representative'):
            entity2_personnel.add(entity2['legal_representative'])
            
        # 查找重叠人员
        overlap = entity1_personnel.intersection(entity2_personnel)
        
        if overlap:
            return {
                'type': 'personnel_overlap',
                'description': '关键人员重叠',
                'details': {
                    'overlapping_personnel': list(overlap),
                    'confidence': 0.95
                }
            }
        return None
        
    def _check_address_similarity(self, entity1: Dict[str, Any], entity2: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """检查地址相似性"""
        addr1 = entity1.get('address', '')
        addr2 = entity2.get('address', '')
        
        if not addr1 or not addr2:
            return None
            
        # 简化的地址相似性算法
        similarity = self._calculate_string_similarity(addr1, addr2)
        
        if similarity > self.similarity_threshold:
            return {
                'type': 'address_similarity',
                'description': '注册地址高度相似',
                'details': {
                    'address1': addr1,
                    'address2': addr2,
                    'similarity_score': similarity,
                    'confidence': similarity
                }
            }
        return None
        
    def _check_business_relationship(self, entity1: Dict[str, Any], entity2: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """检查业务关系"""
        # 检查行业相关性
        industry1 = entity1.get('industry', '')
        industry2 = entity2.get('industry', '')
        
        if industry1 and industry2:
            # 简化的行业关联检查
            related_industries = {
                '软件开发': ['信息技术', '互联网', '人工智能'],
                '投资管理': ['私募基金', '风险投资', '资产管理'],
                '房地产': ['建筑工程', '物业管理', '建材销售']
            }
            
            for main_industry, related in related_industries.items():
                if (main_industry in industry1 and any(r in industry2 for r in related)) or \
                   (main_industry in industry2 and any(r in industry1 for r in related)):
                    return {
                        'type': 'business_relationship',
                        'description': '业务关联性',
                        'details': {
                            'industry1': industry1,
                            'industry2': industry2,
                            'relationship': '上下游产业链关系',
                            'confidence': 0.7
                        }
                    }
        return None
        
    def _calculate_string_similarity(self, str1: str, str2: str) -> float:
        """计算字符串相似度"""
        # 简化的编辑距离算法
        if not str1 or not str2:
            return 0.0
            
        len1, len2 = len(str1), len(str2)
        
        # 创建DP表
        dp = [[0] * (len2 + 1) for _ in range(len1 + 1)]
        
        # 初始化
        for i in range(len1 + 1):
            dp[i][0] = i
        for j in range(len2 + 1):
            dp[0][j] = j
            
        # 填充DP表
        for i in range(1, len1 + 1):
            for j in range(1, len2 + 1):
                if str1[i-1] == str2[j-1]:
                    dp[i][j] = dp[i-1][j-1]
                else:
                    dp[i][j] = min(dp[i-1][j], dp[i][j-1], dp[i-1][j-1]) + 1
                    
        # 计算相似度
        max_len = max(len1, len2)
        edit_distance = dp[len1][len2]
        similarity = 1 - (edit_distance / max_len)
        
        return similarity
        
    def _calculate_risk_level(self, relationships: List[Dict[str, Any]]) -> str:
        """计算关联关系风险等级"""
        if not relationships:
            return '无风险'
            
        max_confidence = max(rel['details']['confidence'] for rel in relationships)
        relationship_count = len(relationships)
        
        # 综合评估风险等级
        if max_confidence > 0.9 or relationship_count >= 3:
            return '高风险'
        elif max_confidence > 0.7 or relationship_count >= 2:
            return '中等风险'
        else:
            return '低风险'

# 示例用法
if __name__ == '__main__':
    print("=== 股权穿透分析演示 ===")
    
    # 创建股权穿透分析器
    analyzer = EquityPenetrationAnalyzer()
    
    # 构建股权结构
    structure = analyzer.build_equity_structure('测试科技有限公司')
    
    print(f"\n股权穿透结构:")
    print(f"总实体数: {structure['total_entities']}")
    print(f"总关系数: {structure['total_relations']}")
    print(f"穿透层级数: {len(structure['layers'])}")
    
    print(f"\n最终控制人:")
    for controller in structure['ultimate_controllers'][:3]:  # 显示前3个
        print(f"- {controller['controller_name']} ({controller['controller_type']})")
        print(f"  最终控制比例: {controller['ultimate_ratio']:.2%}")
        print(f"  控制链长度: {controller['control_chain_length']}")
    
    if structure['cross_holdings']:
        print(f"\n发现交叉持股:")
        for cross in structure['cross_holdings']:
            print(f"- 涉及实体: {', '.join(cross['entity_names'])}")
    
    print(f"\n=== 关联方分析演示 ===")
    
    # 创建关联方分析器
    related_analyzer = RelatedPartyAnalyzer()
    
    # 添加测试实体
    entities = [
        {
            'id': 'comp1',
            'name': '测试科技有限公司',
            'legal_representative': '张三',
            'address': '北京市朝阳区xxx街道123号',
            'industry': '软件开发'
        },
        {
            'id': 'comp2', 
            'name': '关联科技有限公司',
            'legal_representative': '张三',  # 相同法代
            'address': '北京市朝阳区xxx街道125号',  # 相似地址
            'industry': '信息技术'
        }
    ]
    
    for entity in entities:
        related_analyzer.add_entity_info(entity['id'], entity)
    
    # 检测关联方
    related_analysis = related_analyzer.detect_related_parties('comp1')
    
    print(f"关联方数量: {len(related_analysis['related_parties'])}")
    for party in related_analysis['related_parties']:
        print(f"\n关联方: {party['entity_name']}")
        print(f"风险等级: {party['risk_level']}")
        for rel in party['relationships']:
            print(f"- {rel['description']}: 置信度 {rel['details']['confidence']:.2%}")
