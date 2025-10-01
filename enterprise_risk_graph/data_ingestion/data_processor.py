"""
数据接入处理器
Data Ingestion Processor for Multiple Data Sources
"""

import json
import pandas as pd
import re
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime
from decimal import Decimal
import hashlib
import logging
from abc import ABC, abstractmethod

from ..models.entities import (
    Enterprise, Person, BankAccount, Contract, RiskEvent,
    EquityRelation, GuaranteeRelation, TransactionRelation, 
    EmploymentRelation, JudicialRelation, NodeType, EdgeType
)

logger = logging.getLogger(__name__)

class DataProcessor(ABC):
    """数据处理器基类"""
    
    @abstractmethod
    def process(self, data: Any) -> Tuple[List, List]:
        """处理数据，返回节点和边的列表"""
        pass
    
    def encrypt_sensitive_data(self, data: str) -> str:
        """加密敏感数据"""
        return hashlib.sha256(data.encode()).hexdigest()
    
    def standardize_entity_id(self, entity_type: str, identifier: str) -> str:
        """标准化实体ID"""
        return f"{entity_type}_{hashlib.md5(identifier.encode()).hexdigest()}"

class BusinessRegistrationProcessor(DataProcessor):
    """工商注册数据处理器"""
    
    def process(self, data: Dict) -> Tuple[List[Enterprise], List]:
        """处理工商注册数据"""
        enterprises = []
        edges = []
        
        try:
            # 创建企业节点
            enterprise = Enterprise(
                id=self.standardize_entity_id("enterprise", data.get("unified_social_credit_code", "")),
                name=data.get("company_name", ""),
                unified_social_credit_code=data.get("unified_social_credit_code", ""),
                registered_capital=Decimal(str(data.get("registered_capital", 0))),
                establishment_date=self._parse_date(data.get("establishment_date")),
                business_status=data.get("business_status", ""),
                industry_code=data.get("industry_code", ""),
                registered_address=data.get("registered_address", ""),
                legal_representative=data.get("legal_representative", ""),
                created_at=datetime.now(),
                updated_at=datetime.now(),
                properties=data
            )
            enterprises.append(enterprise)
            
            # 处理法人代表关系
            if data.get("legal_representative"):
                person_id = self.standardize_entity_id("person", data["legal_representative"])
                employment_edge = EmploymentRelation(
                    source_id=person_id,
                    target_id=enterprise.id,
                    weight=1.0,
                    position="法定代表人",
                    start_date=enterprise.establishment_date or datetime.now(),
                    created_at=datetime.now(),
                    updated_at=datetime.now(),
                    properties={"role": "legal_representative"}
                )
                edges.append(employment_edge)
            
        except Exception as e:
            logger.error(f"处理工商注册数据失败: {e}")
            
        return enterprises, edges
    
    def _parse_date(self, date_str: str) -> Optional[datetime]:
        """解析日期字符串"""
        if not date_str:
            return None
        try:
            return datetime.strptime(date_str, "%Y-%m-%d")
        except:
            return None

class EquityStructureProcessor(DataProcessor):
    """股权结构数据处理器"""
    
    def process(self, data: Dict) -> Tuple[List, List[EquityRelation]]:
        """处理股权结构数据"""
        nodes = []
        edges = []
        
        try:
            investor_id = self.standardize_entity_id(
                data.get("investor_type", "enterprise"), 
                data.get("investor_identifier", "")
            )
            investee_id = self.standardize_entity_id(
                "enterprise", 
                data.get("investee_identifier", "")
            )
            
            equity_edge = EquityRelation(
                source_id=investor_id,
                target_id=investee_id,
                weight=float(data.get("shareholding_ratio", 0)) / 100,
                shareholding_ratio=Decimal(str(data.get("shareholding_ratio", 0))),
                investment_amount=Decimal(str(data.get("investment_amount", 0))) if data.get("investment_amount") else None,
                investment_date=self._parse_date(data.get("investment_date")),
                created_at=datetime.now(),
                updated_at=datetime.now(),
                properties=data
            )
            edges.append(equity_edge)
            
        except Exception as e:
            logger.error(f"处理股权结构数据失败: {e}")
            
        return nodes, edges
    
    def _parse_date(self, date_str: str) -> Optional[datetime]:
        if not date_str:
            return None
        try:
            return datetime.strptime(date_str, "%Y-%m-%d")
        except:
            return None

class JudicialDataProcessor(DataProcessor):
    """司法数据处理器"""
    
    def process(self, data: Dict) -> Tuple[List[RiskEvent], List[JudicialRelation]]:
        """处理司法诉讼数据"""
        nodes = []
        edges = []
        
        try:
            # 创建司法事件节点
            event = RiskEvent(
                id=self.standardize_entity_id("event", data.get("case_number", "")),
                name=f"司法案件_{data.get('case_number', '')}",
                event_type="judicial_case",
                severity=self._determine_case_severity(data),
                description=data.get("case_description", ""),
                occurrence_date=self._parse_date(data.get("filing_date")),
                created_at=datetime.now(),
                updated_at=datetime.now(),
                properties=data
            )
            nodes.append(event)
            
            # 创建司法关系边
            if data.get("plaintiff_id") and data.get("defendant_id"):
                judicial_edge = JudicialRelation(
                    source_id=data["plaintiff_id"],
                    target_id=data["defendant_id"],
                    weight=self._calculate_judicial_weight(data),
                    case_number=data.get("case_number", ""),
                    case_type=data.get("case_type", ""),
                    court_name=data.get("court_name", ""),
                    case_status=data.get("case_status", ""),
                    filing_date=self._parse_date(data.get("filing_date")),
                    judgment_date=self._parse_date(data.get("judgment_date")),
                    created_at=datetime.now(),
                    updated_at=datetime.now(),
                    properties=data
                )
                edges.append(judicial_edge)
                
        except Exception as e:
            logger.error(f"处理司法数据失败: {e}")
            
        return nodes, edges
    
    def _determine_case_severity(self, data: Dict) -> str:
        """根据案件信息确定严重程度"""
        case_type = data.get("case_type", "").lower()
        amount = data.get("dispute_amount", 0)
        
        if "刑事" in case_type or amount > 10000000:  # 千万以上
            return "critical"
        elif "行政" in case_type or amount > 1000000:  # 百万以上
            return "high"
        elif amount > 100000:  # 十万以上
            return "medium"
        else:
            return "low"
    
    def _calculate_judicial_weight(self, data: Dict) -> float:
        """计算司法关系权重"""
        base_weight = 0.5
        amount = data.get("dispute_amount", 0)
        
        # 根据争议金额调整权重
        if amount > 10000000:
            return min(1.0, base_weight + 0.5)
        elif amount > 1000000:
            return min(1.0, base_weight + 0.3)
        elif amount > 100000:
            return min(1.0, base_weight + 0.1)
        
        return base_weight
    
    def _parse_date(self, date_str: str) -> Optional[datetime]:
        if not date_str:
            return None
        try:
            return datetime.strptime(date_str, "%Y-%m-%d")
        except:
            return None

class TransactionDataProcessor(DataProcessor):
    """交易流水数据处理器"""
    
    def process(self, data: Dict) -> Tuple[List[BankAccount], List[TransactionRelation]]:
        """处理交易流水数据"""
        nodes = []
        edges = []
        
        try:
            # 创建交易关系边
            transaction_edge = TransactionRelation(
                source_id=data.get("from_account_id", ""),
                target_id=data.get("to_account_id", ""),
                weight=self._calculate_transaction_weight(data),
                transaction_amount=Decimal(str(data.get("amount", 0))),
                transaction_date=self._parse_date(data.get("transaction_date")),
                transaction_type=data.get("transaction_type", ""),
                frequency=data.get("frequency", 1),
                created_at=datetime.now(),
                updated_at=datetime.now(),
                properties=data
            )
            edges.append(transaction_edge)
            
        except Exception as e:
            logger.error(f"处理交易数据失败: {e}")
            
        return nodes, edges
    
    def _calculate_transaction_weight(self, data: Dict) -> float:
        """计算交易权重"""
        amount = float(data.get("amount", 0))
        frequency = int(data.get("frequency", 1))
        
        # 基于金额和频次计算权重
        amount_weight = min(1.0, amount / 10000000)  # 千万为满分
        frequency_weight = min(1.0, frequency / 100)  # 100次为满分
        
        return (amount_weight + frequency_weight) / 2
    
    def _parse_date(self, date_str: str) -> Optional[datetime]:
        if not date_str:
            return None
        try:
            return datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S")
        except:
            try:
                return datetime.strptime(date_str, "%Y-%m-%d")
            except:
                return None

class DataIngestionManager:
    """数据接入管理器"""
    
    def __init__(self):
        self.processors = {
            "business_registration": BusinessRegistrationProcessor(),
            "equity_structure": EquityStructureProcessor(),
            "judicial_data": JudicialDataProcessor(),
            "transaction_data": TransactionDataProcessor()
        }
    
    def process_data(self, data_type: str, data: Any) -> Tuple[List, List]:
        """根据数据类型处理数据"""
        if data_type not in self.processors:
            raise ValueError(f"不支持的数据类型: {data_type}")
        
        processor = self.processors[data_type]
        return processor.process(data)
    
    def batch_process(self, data_batches: List[Tuple[str, Any]]) -> Tuple[List, List]:
        """批量处理数据"""
        all_nodes = []
        all_edges = []
        
        for data_type, data in data_batches:
            try:
                nodes, edges = self.process_data(data_type, data)
                all_nodes.extend(nodes)
                all_edges.extend(edges)
            except Exception as e:
                logger.error(f"批量处理数据失败 - 类型: {data_type}, 错误: {e}")
        
        return all_nodes, all_edges
