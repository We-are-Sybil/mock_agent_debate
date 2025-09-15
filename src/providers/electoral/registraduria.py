"""Registraduría Nacional del Estado Civil data provider."""

import random
from datetime import datetime, timedelta
from typing import Any, Dict, List

from ...core.base_provider import BaseDataProvider
from ...core.data_models import QueryRequest, QueryResponse, DataCategory
from ...core.exceptions import QueryValidationError
from ...utils.data_generator import MockDataGenerator


class RegistraduriaProvider(BaseDataProvider):
    """Provider for Registraduría electoral data."""

    def __init__(self):
        super().__init__(
            name="registraduria",
            category=DataCategory.ELECTORAL,
            description="National Civil Registry - Electoral results, voter registration, candidate data"
        )
        self.generator = MockDataGenerator()

    def get_available_endpoints(self) -> List[str]:
        """Get available Registraduría endpoints."""
        return [
            "electoral_results", "voter_registration", "candidates", "polling_stations",
            "referendums", "electoral_calendar", "voting_participation", "electoral_geography"
        ]

    def validate_query(self, query: QueryRequest) -> bool:
        """Validate Registraduría query parameters."""
        endpoint = query.parameters.get("endpoint")
        if not endpoint:
            raise QueryValidationError("Missing required parameter: endpoint")

        if endpoint not in self.get_available_endpoints():
            raise QueryValidationError(f"Invalid endpoint: {endpoint}. Available: {self.get_available_endpoints()}")

        return True

    def get_schema(self) -> Dict[str, Any]:
        """Get Registraduría data schema."""
        return {
            "provider": "registraduria",
            "endpoints": {
                "electoral_results": {
                    "description": "Electoral results by election and region",
                    "fields": {
                        "election_id": "string",
                        "election_type": "string (presidential, congressional, local)",
                        "year": "number",
                        "region": "string",
                        "candidate": "string",
                        "party": "string",
                        "votes": "number",
                        "percentage": "number"
                    }
                },
                "voter_registration": {
                    "description": "Voter registration statistics",
                    "fields": {
                        "region": "string",
                        "registered_voters": "number",
                        "eligible_population": "number",
                        "registration_rate": "number (percentage)",
                        "demographic_breakdown": "object"
                    }
                },
                "candidates": {
                    "description": "Candidate information",
                    "fields": {
                        "candidate_id": "string",
                        "name": "string",
                        "party": "string",
                        "position": "string",
                        "region": "string",
                        "election_year": "number"
                    }
                }
            },
            "parameters": {
                "endpoint": "string (required)",
                "election_year": "number (optional)",
                "region": "string (optional)",
                "election_type": "string (optional)",
                "party": "string (optional)"
            }
        }

    async def get_data(self, query: QueryRequest) -> QueryResponse:
        """Get Registraduría data based on query parameters."""
        endpoint = query.parameters.get("endpoint")
        election_year = query.parameters.get("election_year")
        region = query.parameters.get("region")
        election_type = query.parameters.get("election_type")
        party = query.parameters.get("party")
        limit = query.limit or 100

        data_records = []

        if endpoint == "electoral_results":
            data_records = self._generate_electoral_results(limit, election_year, region, election_type, party)
        elif endpoint == "voter_registration":
            data_records = self._generate_voter_registration(limit, region)
        elif endpoint == "candidates":
            data_records = self._generate_candidates(limit, election_year, region, party)
        elif endpoint == "polling_stations":
            data_records = self._generate_polling_stations(limit, region)
        elif endpoint == "voting_participation":
            data_records = self._generate_voting_participation(limit, election_year, region)
        else:
            data_records = self._generate_generic_electoral_data(endpoint, limit)

        return QueryResponse(
            success=True,
            data=data_records,
            total_count=len(data_records),
            returned_count=len(data_records),
            query_time_ms=0.0,
            metadata={"endpoint": endpoint, "source": "Registraduría"}
        )

    def _generate_electoral_results(self, limit: int, election_year: int = None,
                                  region: str = None, election_type: str = None,
                                  party: str = None) -> List:
        """Generate electoral results."""
        records = []

        years = [election_year] if election_year else [2022, 2018, 2014, 2010]
        regions = [region] if region else self.generator.colombian_departments()[:10]
        parties = [party] if party else self.generator.political_parties()
        election_types = [election_type] if election_type else ["presidential", "congressional", "local"]

        candidates_per_party = {
            "Centro Democrático": ["Iván Duque", "Óscar Iván Zuluaga", "Marta Lucía Ramírez"],
            "Partido Liberal": ["Humberto de la Calle", "Juan Manuel Santos", "Rafael Pardo"],
            "Pacto Histórico": ["Gustavo Petro", "Francia Márquez", "Roy Barreras"],
            "Cambio Radical": ["Germán Vargas Lleras", "Carlos Fernando Galán"],
            "Partido Conservador": ["Federico Gutiérrez", "David Barguil"],
        }

        records_per_combination = max(1, limit // (len(years) * len(regions) * len(parties)))

        for year in years:
            for reg in regions:
                for party_name in parties:
                    if len(records) >= limit:
                        break

                    candidates = candidates_per_party.get(party_name, [f"Candidate {party_name}"])
                    candidate = random.choice(candidates)

                    votes = random.randint(10000, 500000)
                    total_votes = random.randint(votes, votes * 5)
                    percentage = round((votes / total_votes) * 100, 2)

                    data = {
                        "election_id": f"{year}-{random.choice(election_types)}-{reg}",
                        "election_type": random.choice(election_types),
                        "year": year,
                        "region": reg,
                        "candidate": candidate,
                        "party": party_name,
                        "votes": votes,
                        "percentage": percentage,
                        "total_votes_region": total_votes
                    }

                    records.append(self._create_data_record(
                        record_id=self.generator.generate_id(),
                        data=data,
                        metadata={
                            "election_year": year,
                            "region": reg,
                            "party": party_name
                        }
                    ))

                if len(records) >= limit:
                    break
            if len(records) >= limit:
                break

        return records[:limit]

    def _generate_voter_registration(self, limit: int, region: str = None) -> List:
        """Generate voter registration data."""
        records = []
        regions = [region] if region else self.generator.colombian_departments()

        for reg in regions[:limit]:
            eligible_population = random.randint(500000, 6000000)
            registered_voters = int(eligible_population * random.uniform(0.75, 0.95))
            registration_rate = round((registered_voters / eligible_population) * 100, 1)

            data = {
                "region": reg,
                "registered_voters": registered_voters,
                "eligible_population": eligible_population,
                "registration_rate": registration_rate,
                "last_updated": datetime.now().strftime("%Y-%m-%d"),
                "demographic_breakdown": {
                    "age_18_25": round(random.uniform(15, 25), 1),
                    "age_26_40": round(random.uniform(25, 35), 1),
                    "age_41_60": round(random.uniform(25, 35), 1),
                    "age_60_plus": round(random.uniform(10, 20), 1),
                    "male": round(random.uniform(48, 52), 1),
                    "female": round(random.uniform(48, 52), 1)
                }
            }

            records.append(self._create_data_record(
                record_id=self.generator.generate_id(),
                data=data,
                metadata={"region": reg, "data_type": "voter_registration"}
            ))

        return records

    def _generate_candidates(self, limit: int, election_year: int = None,
                           region: str = None, party: str = None) -> List:
        """Generate candidate data."""
        records = []

        years = [election_year] if election_year else [2022, 2018]
        regions = [region] if region else self.generator.colombian_departments()[:5]
        parties = [party] if party else self.generator.political_parties()

        positions = ["Presidente", "Senador", "Representante", "Gobernador", "Alcalde", "Concejal"]

        first_names = ["Carlos", "María", "José", "Ana", "Luis", "Carmen", "Pedro", "Luz", "Juan", "Patricia"]
        last_names = ["García", "Rodríguez", "López", "Martínez", "González", "Pérez", "Sánchez", "Ramírez"]

        for i in range(limit):
            year = random.choice(years)
            reg = random.choice(regions)
            party_name = random.choice(parties)
            position = random.choice(positions)

            first_name = random.choice(first_names)
            last_name = f"{random.choice(last_names)} {random.choice(last_names)}"
            full_name = f"{first_name} {last_name}"

            data = {
                "candidate_id": f"CAND-{year}-{i:04d}",
                "name": full_name,
                "party": party_name,
                "position": position,
                "region": reg,
                "election_year": year,
                "status": random.choice(["active", "registered", "withdrawn"]),
                "vote_number": random.randint(1, 99) if position in ["Senador", "Representante"] else None
            }

            records.append(self._create_data_record(
                record_id=self.generator.generate_id(),
                data=data,
                metadata={
                    "election_year": year,
                    "position": position,
                    "party": party_name
                }
            ))

        return records

    def _generate_polling_stations(self, limit: int, region: str = None) -> List:
        """Generate polling station data."""
        records = []
        regions = [region] if region else self.generator.colombian_departments()[:limit]

        for reg in regions:
            stations_count = random.randint(50, 500)

            for i in range(min(10, limit // len(regions))):  # Max 10 stations per region
                data = {
                    "station_id": f"MESA-{reg[:3].upper()}-{i+1:03d}",
                    "region": reg,
                    "municipality": random.choice(self.generator.colombian_cities()),
                    "address": f"Calle {random.randint(1, 100)} #{random.randint(1, 50)}-{random.randint(1, 99)}",
                    "registered_voters": random.randint(300, 800),
                    "accessibility": random.choice(["accessible", "partial", "limited"]),
                    "polling_type": random.choice(["urban", "rural"])
                }

                records.append(self._create_data_record(
                    record_id=self.generator.generate_id(),
                    data=data,
                    metadata={"region": reg, "data_type": "polling_station"}
                ))

                if len(records) >= limit:
                    break

            if len(records) >= limit:
                break

        return records

    def _generate_voting_participation(self, limit: int, election_year: int = None,
                                     region: str = None) -> List:
        """Generate voting participation data."""
        records = []

        years = [election_year] if election_year else [2022, 2018, 2014]
        regions = [region] if region else self.generator.colombian_departments()[:limit]

        for year in years:
            for reg in regions:
                if len(records) >= limit:
                    break

                eligible_voters = random.randint(500000, 3000000)
                votes_cast = int(eligible_voters * random.uniform(0.4, 0.7))
                participation_rate = round((votes_cast / eligible_voters) * 100, 1)

                data = {
                    "election_year": year,
                    "region": reg,
                    "eligible_voters": eligible_voters,
                    "votes_cast": votes_cast,
                    "participation_rate": participation_rate,
                    "invalid_votes": int(votes_cast * random.uniform(0.01, 0.05)),
                    "blank_votes": int(votes_cast * random.uniform(0.02, 0.08))
                }

                records.append(self._create_data_record(
                    record_id=self.generator.generate_id(),
                    data=data,
                    metadata={
                        "election_year": year,
                        "region": reg,
                        "data_type": "participation"
                    }
                ))

            if len(records) >= limit:
                break

        return records

    def _generate_generic_electoral_data(self, endpoint: str, limit: int) -> List:
        """Generate generic electoral data for other endpoints."""
        records = []

        for i in range(limit):
            data = {
                "endpoint": endpoint,
                "id": f"{endpoint.upper()}-{i+1:04d}",
                "description": self.generator.random_text(5, 15),
                "status": random.choice(["active", "pending", "completed"]),
                "date": self.generator.random_date().strftime("%Y-%m-%d"),
                "region": random.choice(self.generator.colombian_departments())
            }

            records.append(self._create_data_record(
                record_id=self.generator.generate_id(),
                data=data,
                metadata={"endpoint": endpoint}
            ))

        return records
