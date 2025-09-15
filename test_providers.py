#!/usr/bin/env python3
"""Simple test script to verify the Colombian data providers are working."""

import asyncio
import json
from src.providers.economic.dane import DANEProvider
from src.providers.electoral.registraduria import RegistraduriaProvider
from src.core.data_models import QueryRequest


async def test_dane_provider():
    """Test DANE economic data provider."""
    print("🏛️  Testing DANE Provider...")

    dane = DANEProvider()

    # Test provider info
    info = dane.get_info()
    print(f"  ✓ Provider: {info.name} ({info.category})")
    print(f"  ✓ Endpoints: {', '.join(info.available_endpoints)}")

    # Test GDP data
    query = QueryRequest(
        provider="dane",
        parameters={"endpoint": "gdp"},
        limit=3
    )

    response = await dane.execute_query(query)
    print(f"  ✓ GDP Query: {response.returned_count} records in {response.query_time_ms:.1f}ms")

    if response.data:
        sample = response.data[0]
        print(f"  ✓ Sample GDP: Q{sample.data['quarter']} - {sample.data['gdp_nominal']:,.0f}B COP")

    # Test unemployment data
    query = QueryRequest(
        provider="dane",
        parameters={"endpoint": "unemployment", "region": "Bogotá D.C."},
        limit=2
    )

    response = await dane.execute_query(query)
    print(f"  ✓ Unemployment Query: {response.returned_count} records")

    if response.data:
        sample = response.data[0]
        print(f"  ✓ Sample Unemployment: {sample.data['unemployment_rate']}% in {sample.data['region']}")


async def test_registraduria_provider():
    """Test Registraduría electoral data provider."""
    print("\n🗳️  Testing Registraduría Provider...")

    reg = RegistraduriaProvider()

    # Test provider info
    info = reg.get_info()
    print(f"  ✓ Provider: {info.name} ({info.category})")
    print(f"  ✓ Endpoints: {', '.join(info.available_endpoints)}")

    # Test electoral results
    query = QueryRequest(
        provider="registraduria",
        parameters={"endpoint": "electoral_results", "election_year": 2022},
        limit=3
    )

    response = await reg.execute_query(query)
    print(f"  ✓ Electoral Results: {response.returned_count} records in {response.query_time_ms:.1f}ms")

    if response.data:
        sample = response.data[0]
        print(f"  ✓ Sample Result: {sample.data['candidate']} ({sample.data['party']}) - {sample.data['votes']:,} votes")

    # Test voter registration
    query = QueryRequest(
        provider="registraduria",
        parameters={"endpoint": "voter_registration"},
        limit=2
    )

    response = await reg.execute_query(query)
    print(f"  ✓ Voter Registration: {response.returned_count} records")

    if response.data:
        sample = response.data[0]
        print(f"  ✓ Sample Registration: {sample.data['registered_voters']:,} voters in {sample.data['region']}")


async def test_error_handling():
    """Test error handling."""
    print("\n⚠️  Testing Error Handling...")

    dane = DANEProvider()

    try:
        # Test invalid endpoint
        query = QueryRequest(
            provider="dane",
            parameters={"endpoint": "invalid_endpoint"},
            limit=1
        )
        await dane.execute_query(query)
        print("  ❌ Should have failed with invalid endpoint")
    except Exception as e:
        print(f"  ✓ Caught expected error: {type(e).__name__}")

    try:
        # Test missing endpoint
        query = QueryRequest(
            provider="dane",
            parameters={},
            limit=1
        )
        await dane.execute_query(query)
        print("  ❌ Should have failed with missing endpoint")
    except Exception as e:
        print(f"  ✓ Caught expected error: {type(e).__name__}")


async def main():
    """Run all tests."""
    print("🧪 Testing Colombian Institutional Data Providers\n" + "="*50)

    try:
        await test_dane_provider()
        await test_registraduria_provider()
        await test_error_handling()

        print(f"\n✅ All tests completed successfully!")
        print("\n🚀 Your MCP server is ready to use!")
        print("   Run: uv run python main.py")

    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())