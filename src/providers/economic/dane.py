"""DANE (National Administrative Department of Statistics) data provider."""

import random
from datetime import datetime, timedelta
from typing import Any, Dict, List

from ...core.base_provider import BaseDataProvider
from ...core.data_models import QueryRequest, QueryResponse, DataCategory
from ...core.exceptions import QueryValidationError
from ...utils.data_generator import MockDataGenerator


class DANEProvider(BaseDataProvider):
    """Provider for DANE economic statistics."""

    def __init__(self):
        super().__init__(
            name="dane",
            category=DataCategory.ECONOMIC,
            description="Colombian National Statistics Office - GDP, inflation, employment, poverty data"
        )
        self.generator = MockDataGenerator()

    def get_available_endpoints(self) -> List[str]:
        """Get available DANE endpoints."""
        return [
            "gdp", "inflation", "unemployment", "employment", "poverty",
            "population", "cpi", "industrial_production", "retail_sales"
        ]

    def validate_query(self, query: QueryRequest) -> bool:
        """Validate DANE query parameters."""
        endpoint = query.parameters.get("endpoint")
        if not endpoint:
            raise QueryValidationError("Missing required parameter: endpoint")

        if endpoint not in self.get_available_endpoints():
            raise QueryValidationError(f"Invalid endpoint: {endpoint}. Available: {self.get_available_endpoints()}")

        return True

    def get_schema(self) -> Dict[str, Any]:
        """Get DANE data schema."""
        return {
            "provider": "dane",
            "endpoints": {
                "gdp": {
                    "description": "Gross Domestic Product data",
                    "fields": {
                        "quarter": "string (YYYY-QX format)",
                        "gdp_nominal": "number (billions COP)",
                        "gdp_real": "number (billions COP, constant prices)",
                        "growth_rate": "number (percentage)",
                        "sector_breakdown": "object"
                    }
                },
                "inflation": {
                    "description": "Consumer Price Index and inflation rates",
                    "fields": {
                        "month": "string (YYYY-MM format)",
                        "cpi": "number (index)",
                        "monthly_inflation": "number (percentage)",
                        "annual_inflation": "number (percentage)",
                        "core_inflation": "number (percentage)"
                    }
                },
                "unemployment": {
                    "description": "Labor market statistics",
                    "fields": {
                        "period": "string (YYYY-MM format)",
                        "unemployment_rate": "number (percentage)",
                        "employment_rate": "number (percentage)",
                        "participation_rate": "number (percentage)",
                        "region": "string",
                        "demographic": "string"
                    }
                }
            },
            "parameters": {
                "endpoint": "string (required)",
                "period": "string (optional, YYYY-MM or YYYY-QX)",
                "region": "string (optional)",
                "start_date": "string (optional, YYYY-MM-DD)",
                "end_date": "string (optional, YYYY-MM-DD)"
            }
        }

    async def get_data(self, query: QueryRequest) -> QueryResponse:
        """Get DANE data based on query parameters."""
        endpoint = query.parameters.get("endpoint")
        period = query.parameters.get("period")
        region = query.parameters.get("region")
        limit = query.limit or 100

        data_records = []

        if endpoint == "gdp":
            data_records = self._generate_gdp_data(limit, period)
        elif endpoint == "inflation":
            data_records = self._generate_inflation_data(limit, period)
        elif endpoint == "unemployment":
            data_records = self._generate_unemployment_data(limit, period, region)
        elif endpoint == "employment":
            data_records = self._generate_employment_data(limit, period, region)
        elif endpoint == "poverty":
            data_records = self._generate_poverty_data(limit, region)
        elif endpoint == "population":
            data_records = self._generate_population_data(limit, region)
        else:
            data_records = self._generate_generic_economic_data(endpoint, limit, period)

        return QueryResponse(
            success=True,
            data=data_records,
            total_count=len(data_records),
            returned_count=len(data_records),
            query_time_ms=0.0,  # Will be set by base class
            metadata={"endpoint": endpoint, "source": "DANE"}
        )

    def _generate_gdp_data(self, limit: int, period: str = None) -> List:
        """Generate GDP data."""
        records = []
        current_date = datetime.now()

        for i in range(limit):
            quarter_date = current_date - timedelta(days=90 * i)
            quarter = f"{quarter_date.year}-Q{((quarter_date.month - 1) // 3) + 1}"

            gdp_nominal = random.uniform(300000, 400000)  # Billions COP
            growth_rate = random.uniform(-2.0, 5.0)

            data = {
                "quarter": quarter,
                "gdp_nominal": round(gdp_nominal, 2),
                "gdp_real": round(gdp_nominal * 0.85, 2),
                "growth_rate": round(growth_rate, 2),
                "sector_breakdown": {
                    "agriculture": round(random.uniform(5, 8), 1),
                    "industry": round(random.uniform(20, 25), 1),
                    "services": round(random.uniform(65, 70), 1)
                }
            }

            records.append(self._create_data_record(
                record_id=self.generator.generate_id(),
                data=data,
                metadata={"indicator": "gdp", "period": quarter}
            ))

        return records

    def _generate_inflation_data(self, limit: int, period: str = None) -> List:
        """Generate inflation data."""
        records = []
        current_date = datetime.now()

        for i in range(limit):
            month_date = current_date - timedelta(days=30 * i)
            month = month_date.strftime("%Y-%m")

            monthly_inflation = random.uniform(-0.5, 2.0)
            annual_inflation = random.uniform(2.0, 8.0)

            data = {
                "month": month,
                "cpi": round(random.uniform(105, 130), 2),
                "monthly_inflation": round(monthly_inflation, 2),
                "annual_inflation": round(annual_inflation, 2),
                "core_inflation": round(annual_inflation * 0.8, 2)
            }

            records.append(self._create_data_record(
                record_id=self.generator.generate_id(),
                data=data,
                metadata={"indicator": "inflation", "period": month}
            ))

        return records

    def _generate_unemployment_data(self, limit: int, period: str = None, region: str = None) -> List:
        """Generate unemployment data."""
        records = []
        regions = [region] if region else self.generator.colombian_departments()[:10]

        records_per_region = max(1, limit // len(regions))

        for reg in regions:
            for i in range(records_per_region):
                date = datetime.now() - timedelta(days=30 * i)
                period_str = date.strftime("%Y-%m")

                data = {
                    "period": period_str,
                    "unemployment_rate": round(random.uniform(8.0, 15.0), 1),
                    "employment_rate": round(random.uniform(85.0, 92.0), 1),
                    "participation_rate": round(random.uniform(60.0, 70.0), 1),
                    "region": reg,
                    "demographic": random.choice(["total", "men", "women", "youth", "adults"])
                }

                records.append(self._create_data_record(
                    record_id=self.generator.generate_id(),
                    data=data,
                    metadata={"indicator": "unemployment", "region": reg, "period": period_str}
                ))

                if len(records) >= limit:
                    break
            if len(records) >= limit:
                break

        return records[:limit]

    def _generate_employment_data(self, limit: int, period: str = None, region: str = None) -> List:
        """Generate employment data."""
        records = []
        sectors = ["agriculture", "industry", "services", "construction", "commerce"]

        for i in range(limit):
            date = datetime.now() - timedelta(days=30 * i)
            period_str = date.strftime("%Y-%m")

            data = {
                "period": period_str,
                "total_employed": random.randint(20000000, 23000000),
                "formal_employment": round(random.uniform(45.0, 55.0), 1),
                "informal_employment": round(random.uniform(45.0, 55.0), 1),
                "sector": random.choice(sectors),
                "region": region or random.choice(self.generator.colombian_departments())
            }

            records.append(self._create_data_record(
                record_id=self.generator.generate_id(),
                data=data,
                metadata={"indicator": "employment", "period": period_str}
            ))

        return records

    def _generate_poverty_data(self, limit: int, region: str = None) -> List:
        """Generate poverty data."""
        records = []
        regions = [region] if region else self.generator.colombian_departments()[:limit]

        for reg in regions:
            data = {
                "region": reg,
                "year": random.randint(2020, 2024),
                "monetary_poverty": round(random.uniform(25.0, 45.0), 1),
                "extreme_poverty": round(random.uniform(5.0, 15.0), 1),
                "multidimensional_poverty": round(random.uniform(15.0, 35.0), 1),
                "gini_coefficient": round(random.uniform(0.45, 0.55), 3)
            }

            records.append(self._create_data_record(
                record_id=self.generator.generate_id(),
                data=data,
                metadata={"indicator": "poverty", "region": reg}
            ))

            if len(records) >= limit:
                break

        return records

    def _generate_population_data(self, limit: int, region: str = None) -> List:
        """Generate population data."""
        records = []
        regions = [region] if region else self.generator.colombian_departments()[:limit]

        for reg in regions:
            population = random.randint(100000, 8000000) if reg != "Bogotá D.C." else random.randint(7000000, 8500000)

            data = {
                "region": reg,
                "year": random.randint(2020, 2024),
                "total_population": population,
                "urban_population": round(population * random.uniform(0.6, 0.9)),
                "rural_population": round(population * random.uniform(0.1, 0.4)),
                "population_density": round(population / random.uniform(1000, 50000), 2)
            }

            records.append(self._create_data_record(
                record_id=self.generator.generate_id(),
                data=data,
                metadata={"indicator": "population", "region": reg}
            ))

            if len(records) >= limit:
                break

        return records

    def _generate_generic_economic_data(self, endpoint: str, limit: int, period: str = None) -> List:
        """Generate generic economic data for other endpoints."""
        records = []

        for i in range(limit):
            date = datetime.now() - timedelta(days=30 * i)
            period_str = date.strftime("%Y-%m")

            data = {
                "indicator": endpoint,
                "period": period_str,
                "value": round(random.uniform(50, 150), 2),
                "change_monthly": round(random.uniform(-5, 5), 2),
                "change_annual": round(random.uniform(-10, 10), 2)
            }

            records.append(self._create_data_record(
                record_id=self.generator.generate_id(),
                data=data,
                metadata={"indicator": endpoint, "period": period_str}
            ))

        return records
