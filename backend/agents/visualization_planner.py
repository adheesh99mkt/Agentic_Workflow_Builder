"""
Visualization Planner Agent
Intelligently suggests the best chart types and table configurations based on data structure.
Acts as an expert Data Analyst / Power BI specialist, recommending visualizations that maximize insight.
"""

from typing import Dict, List, Any, Optional, Union, Tuple
import logging
import math
from datetime import datetime
from backend.services.studio.mcp_memory import mcp_memory_service

logger = logging.getLogger(__name__)


class VisualizationPlannerAgent:
    """
    Expert system for recommending data visualizations.
    
    Capabilities:
    1. Data Profiling: Deep analysis of column types, cardinality, and distributions.
    2. Intent Matching: Maps business intent (comparison, composition, relationship) to chart families.
    3. Power BI-style Config: Suggests sorting, coloring, aggregations, and layout.
    4. Advanced Charts: KPI Cards, Combo Charts, Doughnuts, Maps, Pivot Tables.
    5. Specialized Charts: Sankey, Waterfall, Candlestick, Radar, Boxplot.
    """
    
    def __init__(self):
        self.chart_types = {
            # --- Original Types (Preserved) ---
            "table": "Detailed data table with sorting and filtering",
            "bar": "Compare values across categories (Horizontal)",
            "line": "Show trends over time or sequence",
            "pie": "Show part-to-whole relationships",
            "area": "Show cumulative trends over time",
            "scatter": "Show correlation between two variables",
            "heatmap": "Show data density in 2D grid",
            "treemap": "Show hierarchical data with nested rectangles",
            "funnel": "Show conversion or process flow",
            "radar": "Compare multiple variables across categories",
            "sankey": "Show flow between nodes",
            "waterfall": "Show cumulative effect of sequential values",
            "candlestick": "Show OHLC (Open, High, Low, Close) data",
            "gauge": "Show single metric against target",
            "boxplot": "Show statistical distribution", # Kept as requested
            
            # --- Advanced Types (Added for Expert Analysis) ---
            "kpi_card": "Single headline metric with status indicator",
            "pivot_table": "Matrix / Cross-tabulated summary",
            "column": "Vertical categorical comparison",
            "doughnut": "Modern part-to-whole share",
            "stacked_bar": "Composition within categories",
            "combo": "Dual-axis comparison (Line + Column)",
            "bubble": "Multi-dimensional correlation (Scatter + Size)",
            "histogram": "Frequency distribution analysis"
        }

    def suggest_visualizations(
        self,
        data: List[Dict[str, Any]],
        columns: List[str],
        intent: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Expert recommendation engine for visualizations.
        """
        if not data or not columns:
            return []

        suggestions = []
        
        # 1. PROFILE DATA
        profile = self._profile_data(data, columns)
        
        # 2. CHECK FOR KPIs (Single Value)
        # Suggest if single row or explicit summary intent
        if (len(data) == 1 and len(profile['numeric']) >= 1) or (intent and intent.get('objective') == 'summary'):
            suggestions.extend(self._suggest_kpis(profile, data[0] if len(data) == 1 else data))

        # 3. DETECT INTENT & PATTERNS
        suggestions.extend(self._analyze_patterns(profile, data, intent, columns))

        # 4. ALWAYS INCLUDE ROBUST TABLE (Detailed Table)
        suggestions.append(self._suggest_advanced_table(profile))

        # 5. SPECIALIZED CHART CHECKS (Original Logic Preserved)
        if self._is_flow_data(columns):
            suggestions.extend(self._suggest_flow_charts(columns)) # Sankey, Funnel
            
        if self._is_ohlc_data(columns):
            suggestions.extend(self._suggest_ohlc_charts(columns)) # Candlestick
            
        if self._is_hierarchical(columns):
             suggestions.extend(self._suggest_hierarchical_charts(columns)) # Treemap

        # 6. REFINE & PRIORITIZE
        suggestions = self._refine_and_prioritize(suggestions, intent)
        
        # Deduplicate by type (keeping highest priority)
        return self._deduplicate(suggestions)[:6]

    def _profile_data(self, data: List[Dict[str, Any]], columns: List[str]) -> Dict[str, Any]:
        """Deep data profiling."""
        profile = {
            'numeric': [],
            'temporal': [],
            'categorical': [],
            'geo': [],
            'boolean': [],
            'id_cols': [],
            'stats': {},
            'row_count': len(data)
        }
        
        for col in columns:
            samples = [row[col] for row in data if row.get(col) is not None][:50]
            if not samples:
                continue
                
            col_lower = col.lower()
            
            # Type Detection
            is_numeric = all(isinstance(x, (int, float)) for x in samples)
            is_bool = all(isinstance(x, bool) or str(x).lower() in ['true', 'false', 'yes', 'no'] for x in samples)
            is_temporal = any(k in col_lower for k in ['date', 'time', 'year', 'month', 'day', 'created_at'])
            is_geo = any(k in col_lower for k in ['city', 'country', 'state', 'lat', 'lon', 'region'])
            is_id = any(k in col_lower for k in ['id', 'uuid', 'guid']) and not any(k in col_lower for k in ['valid', 'paid'])

            if is_id:
                profile['id_cols'].append(col)
                profile['categorical'].append(col)
            elif is_bool:
                profile['boolean'].append(col)
                profile['categorical'].append(col)
            elif is_temporal:
                profile['temporal'].append(col)
            elif is_numeric and not is_temporal:
                profile['numeric'].append(col)
                values = [float(x) for x in samples]
                if values:
                    profile['stats'][col] = {
                        'min': min(values),
                        'max': max(values),
                        'avg': sum(values)/len(values),
                        'has_negative': any(v < 0 for v in values) # Important for Pie charts
                    }
            elif is_geo:
                profile['geo'].append(col)
                profile['categorical'].append(col)
            else:
                profile['categorical'].append(col)
                
            # Cardinality
            if col in profile['categorical'] or col in profile['temporal']:
                unique_vals = set(str(x) for x in samples)
                profile['stats'][col] = {
                    'cardinality': len(unique_vals),
                    'is_unique': len(unique_vals) == len(samples)
                }

        return profile

    def _suggest_kpis(self, profile: Dict, row_data: Union[Dict, List]) -> List[Dict]:
        """Suggest KPI Cards."""
        suggestions = []
        row = row_data if isinstance(row_data, dict) else row_data[0] # Handle single row or list
        
        for col in profile['numeric']:
            val = row.get(col)
            if val is None: continue
            
            # Logic for color status
            color = "neutral"
            if any(k in col.lower() for k in ["profit", "revenue", "sales", "score", "conversion"]):
                color = "success" if val >= 0 else "danger"
            elif any(k in col.lower() for k in ["cost", "churn", "error", "latency"]):
                color = "danger" if val > 0 else "success"

            suggestions.append({
                "type": "kpi_card",
                "title": col.replace("_", " ").title(),
                "description": f"Key metric: {col}",
                "config": {
                    "metric": col,
                    "value": val,
                    "format": "currency" if any(k in col.lower() for k in ["revenue", "sales", "cost"]) else "number",
                    "status_color": color
                },
                "priority": 10
            })
        return suggestions

    def _analyze_patterns(self, profile: Dict, data: List[Dict], intent: Optional[Dict], columns: List[str]) -> List[Dict]:
        suggestions = []
        numerics = profile['numeric']
        cats = profile['categorical']
        dates = profile['temporal']
        
        # --- TIME SERIES (Line, Area, Combo) ---
        if dates and numerics:
            date_col = dates[0]
            val_col = numerics[0]
            
            suggestions.append({
                "type": "line",
                "title": f"Trend of {val_col} over {date_col}",
                "description": "Visualize trend over time",
                "config": {"xAxis": date_col, "yAxis": val_col, "showTrendLine": True},
                "priority": 9
            })
            suggestions.append({
                "type": "area",
                "title": f"Cumulative {val_col}",
                "description": "Volume trend",
                "config": {"xAxis": date_col, "yAxis": val_col},
                "priority": 7
            })
            if len(numerics) >= 2:
                suggestions.append({
                    "type": "combo",
                    "title": f"{numerics[0]} vs {numerics[1]}",
                    "description": "Correlate two metrics over time",
                    "config": {"xAxis": date_col, "yAxisLeft": numerics[0], "yAxisRight": numerics[1], "chartTypeLeft": "bar", "chartTypeRight": "line"},
                    "priority": 8
                })

        # --- CATEGORICAL COMPARISON (Bar, Column, Radar) ---
        if cats and numerics:
            cat_col = cats[0]
            val_col = numerics[0]
            cardinality = profile['stats'][cat_col].get('cardinality', 0)
            
            if cardinality > 10:
                suggestions.append({
                    "type": "bar",
                    "title": f"Top {val_col} by {cat_col}",
                    "description": "Ranking (Horizontal)",
                    "config": {"xAxis": cat_col, "yAxis": val_col, "orientation": "horizontal", "sort": "desc", "limit": 10},
                    "priority": 9
                })
            else:
                suggestions.append({
                    "type": "column", # Vertical Bar
                    "title": f"{val_col} by {cat_col}",
                    "description": "Comparison (Vertical)",
                    "config": {"xAxis": cat_col, "yAxis": val_col, "sort": "desc"},
                    "priority": 9
                })

            if len(numerics) >= 3 and cardinality <= 10:
                suggestions.append({
                    "type": "radar",
                    "title": f"{cat_col} Performance Profile",
                    "description": "Multi-variate comparison",
                    "config": {"category": cat_col, "metrics": numerics[:6]},
                    "priority": 6
                })

        # --- COMPOSITION (Pie, Doughnut, Treemap, Stacked Bar) ---
        if cats and numerics:
            cat_col = cats[0]
            val_col = numerics[0]
            has_neg = profile['stats'][val_col].get('has_negative', False)
            cardinality = profile['stats'][cat_col].get('cardinality', 0)
            
            if not has_neg and cardinality <= 8:
                suggestions.append({
                    "type": "doughnut", # Better Pie
                    "title": f"{val_col} Distribution",
                    "description": "Percentage share",
                    "config": {"category": cat_col, "value": val_col, "showTotal": True},
                    "priority": 8
                })
            elif not has_neg:
                suggestions.append({
                    "type": "treemap",
                    "title": f"{val_col} Hierarchy",
                    "description": "Composition for many categories",
                    "config": {"category": cat_col, "value": val_col},
                    "priority": 7
                })
                
            if len(cats) >= 2:
                suggestions.append({
                    "type": "stacked_bar",
                    "title": f"{val_col} by {cats[0]} & {cats[1]}",
                    "description": "Segmented composition",
                    "config": {"xAxis": cats[0], "stackBy": cats[1], "yAxis": val_col},
                    "priority": 8
                })

        # --- CORRELATION (Scatter, Bubble, Heatmap) ---
        if len(numerics) >= 2:
            suggestions.append({
                "type": "scatter",
                "title": f"Correlation: {numerics[0]} vs {numerics[1]}",
                "description": "Relationship analysis",
                "config": {"xAxis": numerics[0], "yAxis": numerics[1]},
                "priority": 7
            })
            if len(numerics) >= 3:
                suggestions.append({
                    "type": "bubble",
                    "title": "3D Correlation",
                    "description": "Scatter with size dimension",
                    "config": {"xAxis": numerics[0], "yAxis": numerics[1], "size": numerics[2]},
                    "priority": 8
                })
                
        if len(cats) >= 2 and len(numerics) >= 1:
            suggestions.append({
                "type": "heatmap",
                "title": f"{numerics[0]} Heatmap",
                "description": "Density matrix",
                "config": {"xAxis": cats[0], "yAxis": cats[1], "value": numerics[0]},
                "priority": 7
            })

        # --- DISTRIBUTION (Histogram, Boxplot) ---
        if len(numerics) >= 1 and len(data) > 20: # Histogram needs data points
            suggestions.append({
                "type": "histogram",
                "title": f"Distribution of {numerics[0]}",
                "description": "Frequency analysis",
                "config": {"metric": numerics[0], "bins": 10},
                "priority": 6
            })
        
        # Boxplot needs raw data usually, or computed stats. 
        # Assuming we pass raw data to frontend or computed stats.
        if len(numerics) >= 1 and len(cats) >= 1:
             suggestions.append({
                "type": "boxplot",
                "title": f"{numerics[0]} Distribution by {cats[0]}",
                "description": "Statistical distribution (Quartiles)",
                "config": {"category": cats[0], "value": numerics[0]},
                "priority": 5
            })

        return suggestions

    def _suggest_advanced_table(self, profile: Dict) -> Dict:
        """Create a highly configured table."""
        column_formats = {}
        for col in profile['numeric']:
            if any(k in col.lower() for k in ['revenue', 'sales', 'cost', 'price']):
                column_formats[col] = "currency"
            elif any(k in col.lower() for k in ['percent', 'rate', 'margin']):
                column_formats[col] = "percentage"
                
        return {
            "type": "table",
            "title": "Data Explorer",
            "description": "Comprehensive data view",
            "config": {
                "pagination": True,
                "sorting": True,
                "filtering": True,
                "column_formats": column_formats,
                "summary_row": "total" if profile['numeric'] else None
            },
            "priority": 1
        }

    # --- SPECIALIZED CHART DETECTORS (Preserved & Enhanced) ---

    def _is_flow_data(self, columns: List[str]) -> bool:
        """Check for Source -> Target flow data."""
        # Check for explicitly flow-related terms
        flow_keywords = ["source", "target", "from", "to", "origin", "destination", "stage", "step", "pipeline"]
        matches = sum(1 for col in columns if any(k in col.lower() for k in flow_keywords))
        return matches >= 2

    def _suggest_flow_charts(self, columns: List[str]) -> List[Dict]:
        suggestions = []
        col_lower = [c.lower() for c in columns]
        
        # Funnel
        if any(k in c for c in col_lower for k in ['stage', 'step', 'status']):
             stage_col = next((c for c in columns if any(k in c.lower() for k in ['stage', 'step'])), columns[0])
             suggestions.append({
                "type": "funnel",
                "title": "Conversion Process", 
                "description": "Stage-wise funnel",
                "config": {"stage": stage_col, "sort": "desc"},
                "priority": 8
             })

        # Sankey
        if any(k in c for c in col_lower for k in ['source', 'from']) and any(k in c for c in col_lower for k in ['target', 'to']):
            source = next((c for c in columns if any(k in c.lower() for k in ['source', 'from'])), None)
            target = next((c for c in columns if any(k in c.lower() for k in ['target', 'to'])), None)
            if source and target:
                suggestions.append({
                    "type": "sankey",
                    "title": "Flow Diagram",
                    "description": "Source to Target flow",
                    "config": {"source": source, "target": target},
                    "priority": 8
                })
        return suggestions

    def _is_ohlc_data(self, columns: List[str]) -> bool:
        """Check for Open, High, Low, Close data (Stock/Financial)."""
        ohlc = ["open", "high", "low", "close"]
        return sum(1 for col in columns if any(k in col.lower() for k in ohlc)) >= 3

    def _suggest_ohlc_charts(self, columns: List[str]) -> List[Dict]:
        return [{
            "type": "candlestick",
            "title": "Market Data",
            "description": "OHLC Financial Chart",
            "config": {
                "open": next((c for c in columns if "open" in c.lower()), None),
                "high": next((c for c in columns if "high" in c.lower()), None),
                "low": next((c for c in columns if "low" in c.lower()), None),
                "close": next((c for c in columns if "close" in c.lower()), None)
            },
            "priority": 9
        }]

    def _is_hierarchical(self, columns: List[str]) -> bool:
        """Check for hierarchical data."""
        return any(k in c.lower() for c in columns for k in ["parent", "category", "group", "hierarchy"])

    def _suggest_hierarchical_charts(self, columns: List[str]) -> List[Dict]:
        cat_cols = [c for c in columns if any(k in c.lower() for k in ["category", "group", "parent"])]
        if not cat_cols: return []
        
        return [{
            "type": "treemap",
            "title": "Hierarchical Composition",
            "description": "Nested rectangles",
            "config": {"hierarchy": cat_cols},
            "priority": 7
        }]

    def _refine_and_prioritize(self, suggestions: List[Dict], intent: Optional[Dict]) -> List[Dict]:
        """Rank suggestions based on explicit user intent."""
        if not intent:
            return sorted(suggestions, key=lambda x: x.get('priority', 0), reverse=True)

        intent_text = str(intent).lower()
        objective = intent.get('objective', '').lower()
        analysis_type = intent.get('analysis_type', '').lower()

        for s in suggestions:
            # Boost matches
            if s['type'] in intent_text: s['priority'] += 5
            if analysis_type == 'trend' and s['type'] in ['line', 'area', 'combo']: s['priority'] += 3
            if analysis_type == 'comparison' and s['type'] in ['bar', 'column', 'radar']: s['priority'] += 3
            if analysis_type == 'distribution' and s['type'] in ['histogram', 'boxplot']: s['priority'] += 3
            
        return sorted(suggestions, key=lambda x: x.get('priority', 0), reverse=True)

    def _deduplicate(self, suggestions: List[Dict]) -> List[Dict]:
        """Remove duplicates keeping high priority."""
        seen = set()
        unique = []
        for s in suggestions:
            if s['type'] not in seen:
                seen.add(s['type'])
                unique.append(s)
        return unique
    
    async def store_visualization_pattern(
        self,
        agent_id: str,
        workspace_id: str,
        agent_type: str,
        data_structure: Dict[str, Any],
        recommended_chart: str,
        success_metric: float = 1.0,
        metadata: Dict[str, Any] = None
    ):
        """
        Store visualization pattern for learning from successful recommendations.
        
        Note: This method is called from the API layer since it needs database access.
        """
        # This is a placeholder - the actual storage happens in the API layer
        # where we have access to the database session
        logger.debug(f"Visualization pattern would be stored in MCP for agent {agent_id}")
        
# Singleton
_planner = None

def get_visualization_planner() -> VisualizationPlannerAgent:
    global _planner
    if _planner is None:
        _planner = VisualizationPlannerAgent()
    return _planner
