from src.manager import Manager
from src.models import Parameters
from src.models import Bill
from src.models import Apartment, ApartmentSettlement, TenantSettlement
import pytest

def test_apartment_costs_with_optional_parameters():
    manager = Manager(Parameters())
    manager.bills.append(Bill(
        apartment='apart-polanka',
        date_due='2025-03-15',
        settlement_year=2025,
        settlement_month=2,
        amount_pln=1250.0,
        type='rent'
    ))

    manager.bills.append(Bill(
        apartment='apart-polanka',
        date_due='2024-03-15',
        settlement_year=2024,
        settlement_month=2,
        amount_pln=1150.0,
        type='rent'
    ))

    manager.bills.append(Bill(
        apartment='apart-polanka',
        date_due='2024-02-02',
        settlement_year=2024,
        settlement_month=1,
        amount_pln=222.0,
        type='electricity'
    ))

    costs = manager.get_apartment_costs('apart-polanka', 2024, 3)
    assert costs == 0.0

    costs = manager.get_apartment_costs('apart-polanka', 2024, 1)
    assert costs == 222.0
    
    costs = manager.get_apartment_costs('apart-polanka', 2024)
    assert costs == 1372.0

    costs = manager.get_apartment_costs('apart-polanka')
    assert costs == 3532.0
    
    assert manager.get_apartment_costs('apart-polanka', 2025, 1) == 910.0
    assert manager.get_apartment_costs('apart-polanka', 2025, 3) == 0.0
    assert manager.get_apartment_costs('A1', 2024, 3) is None
    assert manager.get_apartment_costs('apart-polanka', 2025, 13) is None


def test_create_apartment_settlement():
    manager = Manager(Parameters())

    settlement = manager.create_apartment_settlement('apart-polanka', 2025, 1)
    assert isinstance(settlement, ApartmentSettlement)
    assert settlement.apartment == 'apart-polanka'
    assert settlement.year == 2025
    assert settlement.month == 1
    assert settlement.total_rent_pln == 0.0
    assert settlement.total_bills_pln == 910.0
    assert settlement.total_due_pln == -910.0

    settlement = manager.create_apartment_settlement('apart-polanka', 2025, 2)
    assert isinstance(settlement, ApartmentSettlement)
    assert settlement.apartment == 'apart-polanka'
    assert settlement.year == 2025
    assert settlement.month == 2
    assert settlement.total_rent_pln == 0.0
    assert settlement.total_bills_pln == 0.0
    assert settlement.total_due_pln == 0.0

    assert manager.create_apartment_settlement('A1', 2025, 1) is None

def test_create_tenant_settlements():
    manager = Manager(Parameters())
    apartment_settlement = manager.create_apartment_settlement('apart-polanka', 2025, 1)

    settlements = manager.create_tenant_settlements(apartment_settlement)
    assert len(settlements) == 3
    assert {s.tenant for s in settlements} == {'tenant-1', 'tenant-2', 'tenant-3'}
    for s in settlements:
        assert isinstance(s, TenantSettlement)
        assert s.apartment_settlement == 'apart-polanka'
        assert s.year == 2025
        assert s.month == 1
        assert s.bills_pln == pytest.approx(910.0 / 3)
    assert sum(s.bills_pln for s in settlements) == pytest.approx(910.0)

    del manager.tenants['tenant-3']
    settlements = manager.create_tenant_settlements(apartment_settlement)
    assert len(settlements) == 2
    assert all(s.bills_pln == pytest.approx(455.0) for s in settlements)

    del manager.tenants['tenant-2']
    settlements = manager.create_tenant_settlements(apartment_settlement)
    assert len(settlements) == 1
    assert settlements[0].tenant == 'tenant-1'
    assert settlements[0].bills_pln == pytest.approx(910.0)

    manager.tenants.clear()
    assert manager.create_tenant_settlements(apartment_settlement) == []