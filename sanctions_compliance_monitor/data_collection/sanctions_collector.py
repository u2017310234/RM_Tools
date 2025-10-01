"""
Sanctions Data Collector
专门收集各大制裁机构的官方制裁清单和公告
"""
import asyncio
import aiohttp
import xml.etree.ElementTree as ET
import json
import csv
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
import logging
from dataclasses import dataclass
from urllib.parse import urljoin
import re


@dataclass
class SanctionEntry:
    """制裁实体数据结构"""
    uid: str
    name: str
    entity_type: str  # individual, entity, vessel, aircraft
    nationality: Optional[str] = None
    date_of_birth: Optional[str] = None
    place_of_birth: Optional[str] = None
    aliases: List[str] = None
    addresses: List[Dict] = None
    programs: List[str] = None
    remarks: Optional[str] = None
    source: str = ""
    date_added: Optional[str] = None
    date_modified: Optional[str] = None


class SanctionsCollector:
    """制裁数据收集器"""
    
    def __init__(self, config_path: str = "config/sanctions_sources.json"):
        self.session = None
        self.logger = self._setup_logger()
        self.config = self._load_config(config_path)
        
    def _setup_logger(self) -> logging.Logger:
        """设置日志"""
        logger = logging.getLogger(__name__)
        logger.setLevel(logging.INFO)
        
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
            
        return logger
        
    def _load_config(self, config_path: str) -> Dict:
        """加载配置文件"""
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            self.logger.error(f"Failed to load config: {e}")
            return {}
            
    async def __aenter__(self):
        """异步上下文管理器入口"""
        timeout = aiohttp.ClientTimeout(total=60)
        self.session = aiohttp.ClientSession(timeout=timeout)
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """异步上下文管理器出口"""
        if self.session:
            await self.session.close()
            
    async def collect_all_sanctions(self) -> List[SanctionEntry]:
        """收集所有制裁数据"""
        all_sanctions = []
        
        # 收集OFAC数据
        ofac_data = await self._collect_ofac_sanctions()
        all_sanctions.extend(ofac_data)
        
        # 收集UN数据
        un_data = await self._collect_un_sanctions()
        all_sanctions.extend(un_data)
        
        # 收集EU数据
        eu_data = await self._collect_eu_sanctions()
        all_sanctions.extend(eu_data)
        
        # 收集UK数据
        uk_data = await self._collect_uk_sanctions()
        all_sanctions.extend(uk_data)
        
        # 去重处理
        unique_sanctions = self._deduplicate_sanctions(all_sanctions)
        
        self.logger.info(f"Collected {len(unique_sanctions)} unique sanctions entries")
        return unique_sanctions
        
    async def _collect_ofac_sanctions(self) -> List[SanctionEntry]:
        """收集OFAC制裁数据"""
        self.logger.info("Collecting OFAC sanctions data...")
        sanctions = []
        
        ofac_sources = self.config.get('ofac_sources', [])
        for source in ofac_sources:
            if not source.get('enabled', False):
                continue
                
            if source['category'] == 'sanctions_list':
                try:
                    data = await self._fetch_ofac_xml(source['url'])
                    parsed_sanctions = self._parse_ofac_xml(data, source['name'])
                    sanctions.extend(parsed_sanctions)
                    self.logger.info(f"Collected {len(parsed_sanctions)} entries from {source['name']}")
                except Exception as e:
                    self.logger.error(f"Failed to collect from {source['name']}: {e}")
                    
        return sanctions
        
    async def _fetch_ofac_xml(self, url: str) -> str:
        """获取OFAC XML数据"""
        async with self.session.get(url) as response:
            if response.status == 200:
                return await response.text()
            else:
                raise Exception(f"HTTP {response.status}: {response.reason}")
                
    def _parse_ofac_xml(self, xml_data: str, source_name: str) -> List[SanctionEntry]:
        """解析OFAC XML数据"""
        sanctions = []
        
        try:
            root = ET.fromstring(xml_data)
            
            # 解析SDN条目
            for sdn_entry in root.findall('.//sdnEntry'):
                entry = self._parse_ofac_sdn_entry(sdn_entry, source_name)
                if entry:
                    sanctions.append(entry)
                    
        except ET.ParseError as e:
            self.logger.error(f"XML parsing error: {e}")
            
        return sanctions
        
    def _parse_ofac_sdn_entry(self, sdn_entry, source_name: str) -> Optional[SanctionEntry]:
        """解析单个OFAC SDN条目"""
        try:
            uid = sdn_entry.get('uid', '')
            
            # 基本信息
            first_name = sdn_entry.findtext('firstName', '').strip()
            last_name = sdn_entry.findtext('lastName', '').strip()
            name = f"{first_name} {last_name}".strip() or sdn_entry.findtext('title', '').strip()
            
            sdn_type = sdn_entry.get('sdnType', 'individual')
            entity_type = self._normalize_entity_type(sdn_type)
            
            # 程序信息
            programs = []
            for program in sdn_entry.findall('.//program'):
                programs.append(program.text.strip())
                
            # 别名
            aliases = []
            for alias in sdn_entry.findall('.//aka'):
                alias_type = alias.get('type', '')
                alias_name = alias.findtext('firstName', '') + ' ' + alias.findtext('lastName', '')
                aliases.append(alias_name.strip())
                
            # 地址信息
            addresses = []
            for address in sdn_entry.findall('.//address'):
                addr_dict = {
                    'address1': address.findtext('address1', ''),
                    'city': address.findtext('city', ''),
                    'country': address.findtext('country', ''),
                    'postal_code': address.findtext('postalCode', '')
                }
                addresses.append(addr_dict)
                
            # 日期信息
            date_of_birth = sdn_entry.findtext('dateOfBirth', '')
            place_of_birth = sdn_entry.findtext('placeOfBirth', '')
            
            return SanctionEntry(
                uid=uid,
                name=name,
                entity_type=entity_type,
                date_of_birth=date_of_birth or None,
                place_of_birth=place_of_birth or None,
                aliases=aliases if aliases else None,
                addresses=addresses if addresses else None,
                programs=programs,
                source=source_name,
                date_added=datetime.now(timezone.utc).isoformat()
            )
            
        except Exception as e:
            self.logger.error(f"Error parsing SDN entry: {e}")
            return None
            
    async def _collect_un_sanctions(self) -> List[SanctionEntry]:
        """收集UN制裁数据"""
        self.logger.info("Collecting UN sanctions data...")
        sanctions = []
        
        un_sources = self.config.get('un_sources', [])
        for source in un_sources:
            if not source.get('enabled', False):
                continue
                
            if source['category'] == 'sanctions_list':
                try:
                    data = await self._fetch_un_xml(source['url'])
                    parsed_sanctions = self._parse_un_xml(data, source['name'])
                    sanctions.extend(parsed_sanctions)
                    self.logger.info(f"Collected {len(parsed_sanctions)} entries from {source['name']}")
                except Exception as e:
                    self.logger.error(f"Failed to collect from {source['name']}: {e}")
                    
        return sanctions
        
    async def _fetch_un_xml(self, url: str) -> str:
        """获取UN XML数据"""
        async with self.session.get(url) as response:
            if response.status == 200:
                return await response.text()
            else:
                raise Exception(f"HTTP {response.status}: {response.reason}")
                
    def _parse_un_xml(self, xml_data: str, source_name: str) -> List[SanctionEntry]:
        """解析UN XML数据"""
        sanctions = []
        
        try:
            root = ET.fromstring(xml_data)
            
            # 解析个人条目
            for individual in root.findall('.//INDIVIDUAL'):
                entry = self._parse_un_individual(individual, source_name)
                if entry:
                    sanctions.append(entry)
                    
            # 解析实体条目
            for entity in root.findall('.//ENTITY'):
                entry = self._parse_un_entity(entity, source_name)
                if entry:
                    sanctions.append(entry)
                    
        except ET.ParseError as e:
            self.logger.error(f"XML parsing error: {e}")
            
        return sanctions
        
    def _parse_un_individual(self, individual, source_name: str) -> Optional[SanctionEntry]:
        """解析UN个人条目"""
        try:
            uid = individual.get('dataid', '')
            
            # 姓名信息
            first_name = individual.findtext('.//FIRST_NAME', '').strip()
            second_name = individual.findtext('.//SECOND_NAME', '').strip()
            third_name = individual.findtext('.//THIRD_NAME', '').strip()
            fourth_name = individual.findtext('.//FOURTH_NAME', '').strip()
            
            name_parts = [first_name, second_name, third_name, fourth_name]
            name = ' '.join([part for part in name_parts if part])
            
            # 别名
            aliases = []
            for alias in individual.findall('.//INDIVIDUAL_ALIAS'):
                alias_name = alias.findtext('ALIAS_NAME', '').strip()
                if alias_name:
                    aliases.append(alias_name)
                    
            # 日期和地点
            date_of_birth = individual.findtext('.//DATE_OF_BIRTH', '')
            place_of_birth = individual.findtext('.//PLACE_OF_BIRTH', '')
            nationality = individual.findtext('.//NATIONALITY', '')
            
            return SanctionEntry(
                uid=f"UN_{uid}",
                name=name,
                entity_type='individual',
                nationality=nationality or None,
                date_of_birth=date_of_birth or None,
                place_of_birth=place_of_birth or None,
                aliases=aliases if aliases else None,
                source=source_name,
                date_added=datetime.now(timezone.utc).isoformat()
            )
            
        except Exception as e:
            self.logger.error(f"Error parsing UN individual: {e}")
            return None
            
    def _parse_un_entity(self, entity, source_name: str) -> Optional[SanctionEntry]:
        """解析UN实体条目"""
        try:
            uid = entity.get('dataid', '')
            name = entity.findtext('.//FIRST_NAME', '').strip()
            
            # 别名
            aliases = []
            for alias in entity.findall('.//ENTITY_ALIAS'):
                alias_name = alias.findtext('ALIAS_NAME', '').strip()
                if alias_name:
                    aliases.append(alias_name)
                    
            return SanctionEntry(
                uid=f"UN_{uid}",
                name=name,
                entity_type='entity',
                aliases=aliases if aliases else None,
                source=source_name,
                date_added=datetime.now(timezone.utc).isoformat()
            )
            
        except Exception as e:
            self.logger.error(f"Error parsing UN entity: {e}")
            return None
            
    async def _collect_eu_sanctions(self) -> List[SanctionEntry]:
        """收集EU制裁数据"""
        self.logger.info("Collecting EU sanctions data...")
        sanctions = []
        
        eu_sources = self.config.get('eu_sources', [])
        for source in eu_sources:
            if not source.get('enabled', False) or source['category'] != 'sanctions_list':
                continue
                
            try:
                data = await self._fetch_eu_xml(source['url'])
                parsed_sanctions = self._parse_eu_xml(data, source['name'])
                sanctions.extend(parsed_sanctions)
                self.logger.info(f"Collected {len(parsed_sanctions)} entries from {source['name']}")
            except Exception as e:
                self.logger.error(f"Failed to collect from {source['name']}: {e}")
                
        return sanctions
        
    async def _fetch_eu_xml(self, url: str) -> str:
        """获取EU XML数据"""
        async with self.session.get(url) as response:
            if response.status == 200:
                return await response.text()
            else:
                raise Exception(f"HTTP {response.status}: {response.reason}")
                
    def _parse_eu_xml(self, xml_data: str, source_name: str) -> List[SanctionEntry]:
        """解析EU XML数据"""
        sanctions = []
        
        try:
            root = ET.fromstring(xml_data)
            
            # EU XML结构可能不同，需要根据实际结构调整
            for entry in root.findall('.//sanctionEntity'):
                parsed_entry = self._parse_eu_entry(entry, source_name)
                if parsed_entry:
                    sanctions.append(parsed_entry)
                    
        except ET.ParseError as e:
            self.logger.error(f"EU XML parsing error: {e}")
            
        return sanctions
        
    def _parse_eu_entry(self, entry, source_name: str) -> Optional[SanctionEntry]:
        """解析EU制裁条目"""
        # 这里需要根据EU实际的XML结构进行调整
        try:
            uid = entry.get('euReferenceNumber', '')
            name = entry.findtext('nameAlias', '').strip()
            
            return SanctionEntry(
                uid=f"EU_{uid}",
                name=name,
                entity_type='entity',
                source=source_name,
                date_added=datetime.now(timezone.utc).isoformat()
            )
            
        except Exception as e:
            self.logger.error(f"Error parsing EU entry: {e}")
            return None
            
    async def _collect_uk_sanctions(self) -> List[SanctionEntry]:
        """收集UK制裁数据"""
        self.logger.info("Collecting UK sanctions data...")
        sanctions = []
        
        uk_sources = self.config.get('uk_sources', [])
        for source in uk_sources:
            if not source.get('enabled', False) or source['category'] != 'sanctions_list':
                continue
                
            try:
                if source['type'] == 'csv':
                    data = await self._fetch_uk_csv(source['url'])
                    parsed_sanctions = self._parse_uk_csv(data, source['name'])
                    sanctions.extend(parsed_sanctions)
                    self.logger.info(f"Collected {len(parsed_sanctions)} entries from {source['name']}")
            except Exception as e:
                self.logger.error(f"Failed to collect from {source['name']}: {e}")
                
        return sanctions
        
    async def _fetch_uk_csv(self, url: str) -> str:
        """获取UK CSV数据"""
        async with self.session.get(url) as response:
            if response.status == 200:
                return await response.text()
            else:
                raise Exception(f"HTTP {response.status}: {response.reason}")
                
    def _parse_uk_csv(self, csv_data: str, source_name: str) -> List[SanctionEntry]:
        """解析UK CSV数据"""
        sanctions = []
        
        try:
            import io
            csv_file = io.StringIO(csv_data)
            csv_reader = csv.DictReader(csv_file)
            
            for row in csv_reader:
                entry = self._parse_uk_csv_row(row, source_name)
                if entry:
                    sanctions.append(entry)
                    
        except Exception as e:
            self.logger.error(f"UK CSV parsing error: {e}")
            
        return sanctions
        
    def _parse_uk_csv_row(self, row: Dict, source_name: str) -> Optional[SanctionEntry]:
        """解析UK CSV行数据"""
        try:
            # 根据UK实际CSV格式调整字段映射
            name = row.get('Name', '').strip()
            if not name:
                return None
                
            entity_type = self._normalize_entity_type(row.get('Type', 'entity'))
            
            return SanctionEntry(
                uid=f"UK_{row.get('UniqueID', '')}",
                name=name,
                entity_type=entity_type,
                source=source_name,
                date_added=datetime.now(timezone.utc).isoformat()
            )
            
        except Exception as e:
            self.logger.error(f"Error parsing UK CSV row: {e}")
            return None
            
    def _normalize_entity_type(self, entity_type: str) -> str:
        """标准化实体类型"""
        entity_type = entity_type.lower()
        
        if entity_type in ['individual', 'person']:
            return 'individual'
        elif entity_type in ['entity', 'organization', 'company']:
            return 'entity'
        elif entity_type in ['vessel', 'ship']:
            return 'vessel'
        elif entity_type in ['aircraft', 'plane']:
            return 'aircraft'
        else:
            return 'entity'
            
    def _deduplicate_sanctions(self, sanctions: List[SanctionEntry]) -> List[SanctionEntry]:
        """制裁数据去重"""
        seen_names = set()
        unique_sanctions = []
        
        for sanction in sanctions:
            # 简单的基于姓名的去重
            name_key = sanction.name.lower().strip()
            if name_key not in seen_names:
                seen_names.add(name_key)
                unique_sanctions.append(sanction)
                
        return unique_sanctions
        
    def sanctions_to_dict(self, sanctions: List[SanctionEntry]) -> List[Dict]:
        """将制裁数据转换为字典列表"""
        return [
            {
                'uid': s.uid,
                'name': s.name,
                'entity_type': s.entity_type,
                'nationality': s.nationality,
                'date_of_birth': s.date_of_birth,
                'place_of_birth': s.place_of_birth,
                'aliases': s.aliases,
                'addresses': s.addresses,
                'programs': s.programs,
                'remarks': s.remarks,
                'source': s.source,
                'date_added': s.date_added,
                'date_modified': s.date_modified
            }
            for s in sanctions
        ]


async def main():
    """主函数示例"""
    async with SanctionsCollector() as collector:
        sanctions = await collector.collect_all_sanctions()
        
        # 保存结果
        result = collector.sanctions_to_dict(sanctions)
        with open('sanctions_data.json', 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
            
        print(f"Collected {len(result)} sanctions entries")


if __name__ == "__main__":
    asyncio.run(main())
