"""
Report Generator
制裁合规报告生成器
"""
import json
import logging
from datetime import datetime, timezone, timedelta
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass, asdict
from pathlib import Path
import jinja2
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from reportlab.graphics.shapes import Drawing
from reportlab.graphics.charts.piecharts import Pie
from reportlab.graphics.charts.barcharts import VerticalBarChart
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from io import BytesIO
import base64

@dataclass
class ReportConfig:
    """报告配置"""
    title: str
    subtitle: str
    author: str
    department: str
    classification: str
    time_range: str
    include_charts: bool = True
    include_details: bool = True
    include_recommendations: bool = True
    output_format: str = "pdf"  # pdf, html, excel

class ComplianceReportGenerator:
    """合规报告生成器"""
    
    def __init__(self, template_dir: str = "reports/templates"):
        self.logger = self._setup_logger()
        self.template_dir = Path(template_dir)
        self.template_env = self._setup_jinja_env()
        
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
        
    def _setup_jinja_env(self) -> jinja2.Environment:
        """设置Jinja2环境"""
        try:
            loader = jinja2.FileSystemLoader(str(self.template_dir))
        except:
            loader = jinja2.DictLoader({
                'report_template.html': self._get_default_html_template(),
                'executive_summary.html': self._get_executive_summary_template()
            })
            
        env = jinja2.Environment(
            loader=loader,
            autoescape=jinja2.select_autoescape(['html', 'xml'])
        )
        return env
        
    def generate_comprehensive_report(
        self, 
        sanctions_data: List[Dict], 
        alerts_data: List[Dict], 
        analysis_results: List[Dict],
        config: ReportConfig
    ) -> Tuple[str, bytes]:
        """生成综合报告"""
        
        # 准备报告数据
        report_data = self._prepare_report_data(
            sanctions_data, alerts_data, analysis_results, config
        )
        
        # 根据输出格式生成报告
        if config.output_format.lower() == "pdf":
            return self._generate_pdf_report(report_data, config)
        elif config.output_format.lower() == "html":
            return self._generate_html_report(report_data, config)
        elif config.output_format.lower() == "excel":
            return self._generate_excel_report(report_data, config)
        else:
            raise ValueError(f"Unsupported output format: {config.output_format}")
            
    def _prepare_report_data(
        self, 
        sanctions_data: List[Dict], 
        alerts_data: List[Dict], 
        analysis_results: List[Dict],
        config: ReportConfig
    ) -> Dict[str, Any]:
        """准备报告数据"""
        
        # 基础统计信息
        stats = {
            "total_sanctions": len(sanctions_data),
            "total_alerts": len(alerts_data),
            "total_analyses": len(analysis_results),
            "high_risk_alerts": len([a for a in alerts_data if a.get("level") == "high"]),
            "medium_risk_alerts": len([a for a in alerts_data if a.get("level") == "medium"]),
            "low_risk_alerts": len([a for a in alerts_data if a.get("level") == "low"]),
        }
        
        # 风险趋势分析
        risk_trend = self._analyze_risk_trends(alerts_data, analysis_results)
        
        # 地理分布分析
        geographic_analysis = self._analyze_geographic_distribution(sanctions_data, alerts_data)
        
        # 实体类型分析
        entity_analysis = self._analyze_entity_types(sanctions_data)
        
        # 来源分析
        source_analysis = self._analyze_data_sources(sanctions_data, alerts_data)
        
        # 关键发现
        key_findings = self._identify_key_findings(sanctions_data, alerts_data, analysis_results)
        
        # 建议措施
        recommendations = self._generate_recommendations(stats, key_findings)
        
        report_data = {
            "config": config,
            "generation_time": datetime.now(timezone.utc),
            "stats": stats,
            "risk_trend": risk_trend,
            "geographic_analysis": geographic_analysis,
            "entity_analysis": entity_analysis,
            "source_analysis": source_analysis,
            "key_findings": key_findings,
            "recommendations": recommendations,
            "raw_data": {
                "sanctions": sanctions_data[:100],  # 限制数量避免报告过大
                "alerts": alerts_data[:50],
                "analyses": analysis_results[:50]
            }
        }
        
        return report_data
        
    def _analyze_risk_trends(self, alerts_data: List[Dict], analysis_results: List[Dict]) -> Dict[str, Any]:
        """分析风险趋势"""
        # 按时间分组统计
        daily_stats = {}
        
        for alert in alerts_data:
            timestamp = alert.get("timestamp", datetime.now(timezone.utc))
            if isinstance(timestamp, str):
                timestamp = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
            
            date_key = timestamp.date().isoformat()
            if date_key not in daily_stats:
                daily_stats[date_key] = {"high": 0, "medium": 0, "low": 0, "total": 0}
                
            level = alert.get("level", "medium")
            daily_stats[date_key][level] += 1
            daily_stats[date_key]["total"] += 1
            
        # 转换为列表格式便于图表显示
        trend_data = []
        for date, stats in sorted(daily_stats.items()):
            trend_data.append({
                "date": date,
                "high_risk": stats["high"],
                "medium_risk": stats["medium"],
                "low_risk": stats["low"],
                "total": stats["total"]
            })
            
        return {
            "daily_trends": trend_data,
            "total_days": len(daily_stats),
            "avg_daily_alerts": sum(s["total"] for s in daily_stats.values()) / len(daily_stats) if daily_stats else 0
        }
        
    def _analyze_geographic_distribution(self, sanctions_data: List[Dict], alerts_data: List[Dict]) -> Dict[str, Any]:
        """分析地理分布"""
        country_stats = {}
        
        # 统计制裁数据中的国家
        for sanction in sanctions_data:
            addresses = sanction.get("addresses", []) or []
            for addr in addresses:
                country = addr.get("country", "").strip()
                if country:
                    country_stats[country] = country_stats.get(country, {"sanctions": 0, "alerts": 0})
                    country_stats[country]["sanctions"] += 1
                    
        # 统计预警数据中的地理位置
        for alert in alerts_data:
            geo_mentions = alert.get("geographic_mentions", []) or []
            for country in geo_mentions:
                country = country.strip()
                if country:
                    if country not in country_stats:
                        country_stats[country] = {"sanctions": 0, "alerts": 0}
                    country_stats[country]["alerts"] += 1
                    
        # 排序并获取前10
        top_countries = sorted(
            country_stats.items(), 
            key=lambda x: x[1]["sanctions"] + x[1]["alerts"], 
            reverse=True
        )[:10]
        
        return {
            "country_stats": dict(country_stats),
            "top_countries": top_countries,
            "total_countries": len(country_stats)
        }
        
    def _analyze_entity_types(self, sanctions_data: List[Dict]) -> Dict[str, Any]:
        """分析实体类型"""
        type_stats = {}
        
        for sanction in sanctions_data:
            entity_type = sanction.get("entity_type", "unknown")
            type_stats[entity_type] = type_stats.get(entity_type, 0) + 1
            
        return {
            "type_distribution": type_stats,
            "most_common_type": max(type_stats.items(), key=lambda x: x[1]) if type_stats else ("unknown", 0)
        }
        
    def _analyze_data_sources(self, sanctions_data: List[Dict], alerts_data: List[Dict]) -> Dict[str, Any]:
        """分析数据来源"""
        source_stats = {}
        
        # 统计制裁数据来源
        for sanction in sanctions_data:
            source = sanction.get("source", "unknown")
            if source not in source_stats:
                source_stats[source] = {"sanctions": 0, "alerts": 0}
            source_stats[source]["sanctions"] += 1
            
        # 统计预警数据来源
        for alert in alerts_data:
            source = alert.get("source", "unknown")
            if source not in source_stats:
                source_stats[source] = {"sanctions": 0, "alerts": 0}
            source_stats[source]["alerts"] += 1
            
        return {
            "source_stats": source_stats,
            "total_sources": len(source_stats)
        }
        
    def _identify_key_findings(self, sanctions_data: List[Dict], alerts_data: List[Dict], analysis_results: List[Dict]) -> List[Dict[str, Any]]:
        """识别关键发现"""
        findings = []
        
        # 高风险预警数量
        high_risk_count = len([a for a in alerts_data if a.get("level") == "high"])
        if high_risk_count > 10:
            findings.append({
                "type": "high_risk_alerts",
                "title": "高风险预警数量较多",
                "description": f"发现{high_risk_count}个高风险预警，需要重点关注。",
                "priority": "critical",
                "recommendation": "建议立即review所有高风险预警，并采取相应的风险控制措施。"
            })
            
        # 新增制裁实体
        recent_sanctions = [s for s in sanctions_data if self._is_recent_date(s.get("date_added"))]
        if len(recent_sanctions) > 5:
            findings.append({
                "type": "new_sanctions",
                "title": "新增制裁实体",
                "description": f"最近新增{len(recent_sanctions)}个制裁实体。",
                "priority": "high",
                "recommendation": "建议更新内部制裁名单，并重新筛查现有客户和交易对手。"
            })
            
        # 地理风险集中
        geo_analysis = self._analyze_geographic_distribution(sanctions_data, alerts_data)
        if geo_analysis["top_countries"]:
            top_country, stats = geo_analysis["top_countries"][0]
            total_events = stats["sanctions"] + stats["alerts"]
            if total_events > 20:
                findings.append({
                    "type": "geographic_concentration",
                    "title": "地理风险集中",
                    "description": f"{top_country}相关的制裁和预警事件达到{total_events}个，风险高度集中。",
                    "priority": "medium",
                    "recommendation": f"建议加强对{top_country}相关业务的合规监控。"
                })
                
        return findings
        
    def _generate_recommendations(self, stats: Dict, key_findings: List[Dict]) -> List[Dict[str, str]]:
        """生成建议措施"""
        recommendations = []
        
        # 基于统计信息的建议
        if stats["high_risk_alerts"] > 5:
            recommendations.append({
                "category": "风险管控",
                "title": "加强高风险预警处理",
                "description": "建议建立专门的高风险预警处理流程，确保及时响应和处置。",
                "priority": "high"
            })
            
        if stats["total_sanctions"] > 1000:
            recommendations.append({
                "category": "系统优化",
                "title": "优化制裁名单管理",
                "description": "考虑引入更高效的制裁名单管理和筛查系统。",
                "priority": "medium"
            })
            
        # 基于关键发现的建议
        for finding in key_findings:
            if finding["priority"] == "critical":
                recommendations.append({
                    "category": "紧急措施",
                    "title": finding["title"],
                    "description": finding["recommendation"],
                    "priority": "critical"
                })
                
        # 通用建议
        recommendations.extend([
            {
                "category": "流程改进",
                "title": "定期审查和更新",
                "description": "建议每月定期审查制裁合规监控系统的有效性，并根据法规变化及时更新。",
                "priority": "medium"
            },
            {
                "category": "培训教育",
                "title": "员工培训",
                "description": "定期开展制裁合规培训，提高员工的风险识别和处置能力。",
                "priority": "medium"
            }
        ])
        
        return recommendations
        
    def _is_recent_date(self, date_str: str, days: int = 30) -> bool:
        """判断是否为最近日期"""
        if not date_str:
            return False
            
        try:
            if isinstance(date_str, str):
                date_obj = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
            else:
                date_obj = date_str
                
            return (datetime.now(timezone.utc) - date_obj).days <= days
        except:
            return False
            
    def _generate_pdf_report(self, report_data: Dict, config: ReportConfig) -> Tuple[str, bytes]:
        """生成PDF报告"""
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=1*inch)
        
        # 获取样式
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            spaceAfter=30,
            alignment=1,  # 居中
            textColor=colors.darkblue
        )
        
        story = []
        
        # 标题页
        story.append(Paragraph(config.title, title_style))
        story.append(Paragraph(config.subtitle, styles['Heading2']))
        story.append(Spacer(1, 0.5*inch))
        
        # 基本信息表
        basic_info = [
            ['报告生成时间', report_data['generation_time'].strftime('%Y-%m-%d %H:%M:%S UTC')],
            ['报告作者', config.author],
            ['所属部门', config.department],
            ['时间范围', config.time_range],
            ['分类级别', config.classification]
        ]
        
        basic_table = Table(basic_info, colWidths=[2*inch, 4*inch])
        basic_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(basic_table)
        story.append(PageBreak())
        
        # 执行摘要
        story.append(Paragraph("执行摘要", styles['Heading1']))
        stats = report_data['stats']
        
        summary_data = [
            ['指标', '数值'],
            ['制裁记录总数', str(stats['total_sanctions'])],
            ['预警总数', str(stats['total_alerts'])],
            ['高风险预警', str(stats['high_risk_alerts'])],
            ['中风险预警', str(stats['medium_risk_alerts'])],
            ['低风险预警', str(stats['low_risk_alerts'])],
            ['分析记录数', str(stats['total_analyses'])]
        ]
        
        summary_table = Table(summary_data, colWidths=[3*inch, 2*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.navy),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.lightblue),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(summary_table)
        story.append(Spacer(1, 0.3*inch))
        
        # 关键发现
        if report_data['key_findings']:
            story.append(Paragraph("关键发现", styles['Heading2']))
            for i, finding in enumerate(report_data['key_findings'], 1):
                story.append(Paragraph(f"{i}. {finding['title']}", styles['Heading3']))
                story.append(Paragraph(finding['description'], styles['Normal']))
                story.append(Spacer(1, 0.1*inch))
                
        story.append(PageBreak())
        
        # 建议措施
        if report_data['recommendations']:
            story.append(Paragraph("建议措施", styles['Heading2']))
            for i, rec in enumerate(report_data['recommendations'], 1):
                story.append(Paragraph(f"{i}. {rec['title']}", styles['Heading3']))
                story.append(Paragraph(rec['description'], styles['Normal']))
                story.append(Spacer(1, 0.1*inch))
                
        # 构建PDF
        doc.build(story)
        
        buffer.seek(0)
        pdf_content = buffer.getvalue()
        buffer.close()
        
        filename = f"sanctions_compliance_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        return filename, pdf_content
        
    def _generate_html_report(self, report_data: Dict, config: ReportConfig) -> Tuple[str, bytes]:
        """生成HTML报告"""
        template = self.template_env.get_template('report_template.html')
        
        # 生成图表
        charts = {}
        if config.include_charts:
            charts = self._generate_charts(report_data)
            
        html_content = template.render(
            report_data=report_data,
            config=config,
            charts=charts
        )
        
        filename = f"sanctions_compliance_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        return filename, html_content.encode('utf-8')
        
    def _generate_excel_report(self, report_data: Dict, config: ReportConfig) -> Tuple[str, bytes]:
        """生成Excel报告"""
        buffer = BytesIO()
        
        with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
            # 摘要页
            summary_data = {
                '指标': ['制裁记录总数', '预警总数', '高风险预警', '中风险预警', '低风险预警', '分析记录数'],
                '数值': [
                    report_data['stats']['total_sanctions'],
                    report_data['stats']['total_alerts'],
                    report_data['stats']['high_risk_alerts'],
                    report_data['stats']['medium_risk_alerts'],
                    report_data['stats']['low_risk_alerts'],
                    report_data['stats']['total_analyses']
                ]
            }
            
            summary_df = pd.DataFrame(summary_data)
            summary_df.to_excel(writer, sheet_name='执行摘要', index=False)
            
            # 制裁数据页
            if report_data['raw_data']['sanctions']:
                sanctions_df = pd.DataFrame(report_data['raw_data']['sanctions'])
                sanctions_df.to_excel(writer, sheet_name='制裁数据', index=False)
                
            # 预警数据页
            if report_data['raw_data']['alerts']:
                alerts_df = pd.DataFrame(report_data['raw_data']['alerts'])
                alerts_df.to_excel(writer, sheet_name='预警数据', index=False)
                
            # 地理分布页
            geo_data = report_data['geographic_analysis']
            if geo_data['top_countries']:
                geo_df = pd.DataFrame([
                    {'国家': country, '制裁数': stats['sanctions'], '预警数': stats['alerts']}
                    for country, stats in geo_data['top_countries']
                ])
                geo_df.to_excel(writer, sheet_name='地理分布', index=False)
                
        buffer.seek(0)
        excel_content = buffer.getvalue()
        buffer.close()
        
        filename = f"sanctions_compliance_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        return filename, excel_content
        
    def _generate_charts(self, report_data: Dict) -> Dict[str, str]:
        """生成图表（Base64编码）"""
        charts = {}
        
        # 风险等级分布饼图
        risk_data = [
            report_data['stats']['high_risk_alerts'],
            report_data['stats']['medium_risk_alerts'],
            report_data['stats']['low_risk_alerts']
        ]
        
        if sum(risk_data) > 0:
            plt.figure(figsize=(8, 6))
            plt.pie(risk_data, labels=['高风险', '中风险', '低风险'], autopct='%1.1f%%', 
                   colors=['#ff4444', '#ffaa00', '#44ff44'])
            plt.title('风险等级分布')
            
            buffer = BytesIO()
            plt.savefig(buffer, format='png', bbox_inches='tight')
            buffer.seek(0)
            chart_base64 = base64.b64encode(buffer.getvalue()).decode()
            charts['risk_distribution'] = chart_base64
            plt.close()
            
        # 地理分布条形图
        geo_data = report_data['geographic_analysis']
        if geo_data['top_countries']:
            countries = [country for country, _ in geo_data['top_countries'][:10]]
            totals = [stats['sanctions'] + stats['alerts'] for _, stats in geo_data['top_countries'][:10]]
            
            plt.figure(figsize=(12, 6))
            plt.bar(countries, totals, color='skyblue')
            plt.title('前10个国家/地区风险事件分布')
            plt.xlabel('国家/地区')
            plt.ylabel('事件数量')
            plt.xticks(rotation=45)
            
            buffer = BytesIO()
            plt.savefig(buffer, format='png', bbox_inches='tight')
            buffer.seek(0)
            chart_base64 = base64.b64encode(buffer.getvalue()).decode()
            charts['geographic_distribution'] = chart_base64
            plt.close()
            
        return charts
        
    def _get_default_html_template(self) -> str:
        """获取默认HTML模板"""
        return """
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <title>{{ config.title }}</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 40px; }
                .header { text-align: center; border-bottom: 2px solid #333; padding-bottom: 20px; }
                .stats-table { width: 100%; border-collapse: collapse; margin: 20px 0; }
                .stats-table th, .stats-table td { border: 1px solid #ddd; padding: 8px; text-align: left; }
                .stats-table th { background-color: #f2f2f2; }
                .chart { margin: 20px 0; text-align: center; }
                .recommendations { margin: 20px 0; }
                .recommendation { margin: 10px 0; padding: 10px; background-color: #f9f9f9; border-left: 4px solid #007cba; }
            </style>
        </head>
        <body>
            <div class="header">
                <h1>{{ config.title }}</h1>
                <h2>{{ config.subtitle }}</h2>
                <p>生成时间: {{ report_data.generation_time.strftime('%Y-%m-%d %H:%M:%S UTC') }}</p>
            </div>
            
            <h2>执行摘要</h2>
            <table class="stats-table">
                <tr><th>指标</th><th>数值</th></tr>
                <tr><td>制裁记录总数</td><td>{{ report_data.stats.total_sanctions }}</td></tr>
                <tr><td>预警总数</td><td>{{ report_data.stats.total_alerts }}</td></tr>
                <tr><td>高风险预警</td><td>{{ report_data.stats.high_risk_alerts }}</td></tr>
                <tr><td>中风险预警</td><td>{{ report_data.stats.medium_risk_alerts }}</td></tr>
                <tr><td>低风险预警</td><td>{{ report_data.stats.low_risk_alerts }}</td></tr>
            </table>
            
            {% if report_data.key_findings %}
            <h2>关键发现</h2>
            {% for finding in report_data.key_findings %}
            <div class="recommendation">
                <h3>{{ finding.title }}</h3>
                <p>{{ finding.description }}</p>
            </div>
            {% endfor %}
            {% endif %}
            
            {% if report_data.recommendations %}
            <h2>建议措施</h2>
            <div class="recommendations">
                {% for rec in report_data.recommendations %}
                <div class="recommendation">
                    <h3>{{ rec.title }}</h3>
                    <p>{{ rec.description }}</p>
                    <p><strong>优先级:</strong> {{ rec.priority }}</p>
                </div>
                {% endfor %}
            </div>
            {% endif %}
            
            {% if charts %}
            <h2>数据分析图表</h2>
            {% for chart_name, chart_data in charts.items() %}
            <div class="chart">
                <img src="data:image/png;base64,{{ chart_data }}" alt="{{ chart_name }}">
            </div>
            {% endfor %}
            {% endif %}
        </body>
        </html>
        """
        
    def _get_executive_summary_template(self) -> str:
        """获取执行摘要模板"""
        return """
        <div class="executive-summary">
            <h2>执行摘要</h2>
            <p>本报告涵盖了{{ config.time_range }}期间的制裁合规监控情况。</p>
            
            <div class="key-metrics">
                <h3>关键指标</h3>
                <ul>
                    <li>监控的制裁记录总数: {{ report_data.stats.total_sanctions }}</li>
                    <li>生成的预警总数: {{ report_data.stats.total_alerts }}</li>
                    <li>高风险预警数量: {{ report_data.stats.high_risk_alerts }}</li>
                </ul>
            </div>
            
            {% if report_data.key_findings %}
            <div class="key-findings">
                <h3>主要发现</h3>
                {% for finding in report_data.key_findings %}
                <p><strong>{{ finding.title }}:</strong> {{ finding.description }}</p>
                {% endfor %}
            </div>
            {% endif %}
        </div>
        """

def main():
    """测试函数"""
    # 模拟数据
    sanctions_data = [
        {"name": "Test Entity 1", "entity_type": "individual", "source": "OFAC", "date_added": "2024-01-01T00:00:00Z"},
        {"name": "Test Entity 2", "entity_type": "entity", "source": "UN", "date_added": "2024-01-02T00:00:00Z"}
    ]
    
    alerts_data = [
        {"level": "high", "timestamp": "2024-01-01T10:00:00Z", "source": "system", "geographic_mentions": ["Russia"]},
        {"level": "medium", "timestamp": "2024-01-01T11:00:00Z", "source": "news", "geographic_mentions": ["Iran"]}
    ]
    
    analysis_results = [
        {"risk_score": 0.8, "language": "en", "sentiment": "negative"},
        {"risk_score": 0.6, "language": "zh", "sentiment": "neutral"}
    ]
    
    # 配置
    config = ReportConfig(
        title="制裁合规监控报告",
        subtitle="月度风险评估报告",
        author="合规部",
        department="风险管理部",
        classification="机密",
        time_range="2024年1月",
        output_format="html"
    )
    
    # 生成报告
    generator = ComplianceReportGenerator()
    filename, content = generator.generate_comprehensive_report(
        sanctions_data, alerts_data, analysis_results, config
    )
    
    print(f"Generated report: {filename}")
    print(f"Content length: {len(content)} bytes")

if __name__ == "__main__":
    main()
