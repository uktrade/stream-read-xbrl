"""Tests for stream-read-xbrl."""

from __future__ import annotations

import csv
import pathlib
import tempfile
import typing
from datetime import MINYEAR, date, datetime
from decimal import Decimal

import boto3
import httpx
import pytest
from moto import mock_aws
from stream_zip import ZIP_32, stream_zip

from stream_read_xbrl import (
    stream_read_xbrl_debug,
    stream_read_xbrl_sync,
    stream_read_xbrl_sync_s3_csv,
    stream_read_xbrl_zip,
)

if typing.TYPE_CHECKING:
    import pytest_benchmark.fixture
    import pytest_httpx

expected_data = (
    {
        "administrative_expenses": None,
        "average_number_employees_during_period": Decimal("0.02"),  # Strange, but the source seems to say this
        "balance_sheet_date": date.fromisoformat("2022-12-31"),
        "called_up_share_capital": None,
        "cash_bank_in_hand": Decimal(214222),
        "companies_house_registered_number": "09355500",
        "company_dormant": None,
        "company_id": "09355500",
        "cost_sales": None,
        "creditors_due_after_one_year": None,
        "creditors_due_within_one_year": None,
        "current_assets": Decimal(259832),
        "date": date.fromisoformat("2022-12-31"),
        "debtors": None,
        "depreciation_other_amounts_written_off_tangible_intangible_fixed_assets": None,
        "entity_current_legal_name": "SUGANTHI & VELAVAN LTD",
        "file_type": "html",
        "gross_profit_loss": None,
        "net_assets_liabilities_including_pension_asset_liability": Decimal(375004),
        "net_current_assets_liabilities": Decimal(215234),
        "operating_profit_loss": None,
        "other_operating_charges_format2": None,
        "other_operating_income": None,
        "period_end": date.fromisoformat("2022-12-31"),
        "period_start": date.fromisoformat("2022-12-31"),
        "profit_loss_account_reserve": None,
        "profit_loss_for_period": None,
        "profit_loss_on_ordinary_activities_before_tax": None,
        "raw_materials_consumables": None,
        "run_code": "Prod223_3384",
        "shareholder_funds": Decimal(200),
        "staff_costs": None,
        "tangible_fixed_assets": Decimal(159770),
        "tax_on_profit_or_loss_on_ordinary_activities": None,
        "taxonomy": "http://xbrl.frc.org.uk/fr/2021-01-01/core",
        "total_assets_less_current_liabilities": None,
        "turnover_gross_operating_revenue": None,
        "error": None,
        "zip_url": None,
    },
    {
        "administrative_expenses": None,
        "average_number_employees_during_period": Decimal("0.02"),  # Strange, but the source seems to say this
        "balance_sheet_date": date.fromisoformat("2022-12-31"),
        "called_up_share_capital": None,
        "cash_bank_in_hand": Decimal(118470),
        "companies_house_registered_number": "09355500",
        "company_dormant": None,
        "company_id": "09355500",
        "cost_sales": None,
        "creditors_due_after_one_year": None,
        "creditors_due_within_one_year": None,
        "current_assets": Decimal(160520),
        "date": date.fromisoformat("2022-12-31"),
        "debtors": None,
        "depreciation_other_amounts_written_off_tangible_intangible_fixed_assets": None,
        "entity_current_legal_name": "SUGANTHI & VELAVAN LTD",
        "file_type": "html",
        "gross_profit_loss": None,
        "net_assets_liabilities_including_pension_asset_liability": Decimal(285564),
        "net_current_assets_liabilities": Decimal(125565),
        "operating_profit_loss": None,
        "other_operating_charges_format2": None,
        "other_operating_income": None,
        "period_end": date.fromisoformat("2021-12-31"),
        "period_start": date.fromisoformat("2021-12-31"),
        "profit_loss_account_reserve": None,
        "profit_loss_for_period": None,
        "profit_loss_on_ordinary_activities_before_tax": None,
        "raw_materials_consumables": None,
        "run_code": "Prod223_3384",
        "shareholder_funds": Decimal(150),
        "staff_costs": None,
        "tangible_fixed_assets": Decimal(159999),
        "tax_on_profit_or_loss_on_ordinary_activities": None,
        "taxonomy": "http://xbrl.frc.org.uk/fr/2021-01-01/core",
        "total_assets_less_current_liabilities": None,
        "turnover_gross_operating_revenue": None,
        "error": None,
        "zip_url": None,
    },
    {
        "administrative_expenses": None,
        "average_number_employees_during_period": Decimal(1),
        "balance_sheet_date": date.fromisoformat("2022-08-31"),
        "called_up_share_capital": None,
        "cash_bank_in_hand": None,
        "companies_house_registered_number": "14033910",
        "company_dormant": False,
        "company_id": "14033910",
        "cost_sales": None,
        "creditors_due_after_one_year": None,
        "creditors_due_within_one_year": None,
        "current_assets": Decimal(7558),
        "date": date.fromisoformat("2022-08-31"),
        "debtors": None,
        "depreciation_other_amounts_written_off_tangible_intangible_fixed_assets": None,
        "entity_current_legal_name": "Graham Chisnell Ltd",
        "file_type": "html",
        "gross_profit_loss": None,
        "net_assets_liabilities_including_pension_asset_liability": Decimal(-577),
        "net_current_assets_liabilities": Decimal(140),
        "operating_profit_loss": None,
        "other_operating_charges_format2": None,
        "other_operating_income": None,
        "period_end": date.fromisoformat("2022-08-31"),
        "period_start": date.fromisoformat("2022-08-31"),
        "profit_loss_account_reserve": None,
        "profit_loss_for_period": None,
        "profit_loss_on_ordinary_activities_before_tax": None,
        "raw_materials_consumables": None,
        "run_code": "Prod223_3384",
        "shareholder_funds": Decimal(-577),
        "staff_costs": None,
        "tangible_fixed_assets": Decimal(883),
        "tax_on_profit_or_loss_on_ordinary_activities": None,
        "taxonomy": "http://xbrl.frc.org.uk/fr/2021-01-01/core",
        "total_assets_less_current_liabilities": Decimal(1023),
        "turnover_gross_operating_revenue": None,
        "error": None,
        "zip_url": None,
    },
    {
        "administrative_expenses": None,
        "average_number_employees_during_period": Decimal(3),
        "balance_sheet_date": date.fromisoformat("2022-12-31"),
        "called_up_share_capital": None,
        "cash_bank_in_hand": None,
        "companies_house_registered_number": "14068295",
        "company_dormant": True,
        "company_id": "14068295",
        "cost_sales": None,
        "creditors_due_after_one_year": None,
        "creditors_due_within_one_year": None,
        "current_assets": Decimal(100),
        "date": date.fromisoformat("2022-12-31"),
        "debtors": None,
        "depreciation_other_amounts_written_off_tangible_intangible_fixed_assets": None,
        "entity_current_legal_name": "Allied London Developments Four Limited",
        "file_type": "html",
        "gross_profit_loss": None,
        "net_assets_liabilities_including_pension_asset_liability": Decimal(100),
        "net_current_assets_liabilities": Decimal(100),
        "operating_profit_loss": None,
        "other_operating_charges_format2": None,
        "other_operating_income": None,
        "period_end": date.fromisoformat("2022-12-31"),
        "period_start": date.fromisoformat("2022-12-31"),
        "profit_loss_account_reserve": None,
        "profit_loss_for_period": None,
        "profit_loss_on_ordinary_activities_before_tax": None,
        "raw_materials_consumables": None,
        "run_code": "Prod223_3384",
        "shareholder_funds": Decimal(100),
        "staff_costs": None,
        "tangible_fixed_assets": None,
        "tax_on_profit_or_loss_on_ordinary_activities": None,
        "taxonomy": "http://xbrl.frc.org.uk/fr/2021-01-01/core",
        "total_assets_less_current_liabilities": Decimal(100),
        "turnover_gross_operating_revenue": None,
        "error": None,
        "zip_url": None,
    },
    {
        "administrative_expenses": None,
        "average_number_employees_during_period": Decimal(1),
        "balance_sheet_date": date.fromisoformat("2022-08-31"),
        "called_up_share_capital": None,
        "cash_bank_in_hand": None,
        "companies_house_registered_number": "NI681295",
        "company_dormant": False,
        "company_id": "NI681295",
        "cost_sales": None,
        "creditors_due_after_one_year": None,
        "creditors_due_within_one_year": None,
        "current_assets": Decimal(10346),
        "date": date.fromisoformat("2022-08-31"),
        "debtors": None,
        "depreciation_other_amounts_written_off_tangible_intangible_fixed_assets": None,
        "entity_current_legal_name": "DAVIDSON ONLINE TRAINING (DOT) LIMITED",
        "file_type": "html",
        "gross_profit_loss": None,
        "net_assets_liabilities_including_pension_asset_liability": Decimal(3437),
        "net_current_assets_liabilities": Decimal(3887),
        "operating_profit_loss": None,
        "other_operating_charges_format2": None,
        "other_operating_income": None,
        "period_end": date.fromisoformat("2022-08-31"),
        "period_start": date.fromisoformat("2022-08-31"),
        "profit_loss_account_reserve": None,
        "profit_loss_for_period": None,
        "profit_loss_on_ordinary_activities_before_tax": None,
        "raw_materials_consumables": None,
        "run_code": "Prod223_3384",
        "shareholder_funds": Decimal(3437),
        "staff_costs": None,
        "tangible_fixed_assets": None,
        "tax_on_profit_or_loss_on_ordinary_activities": None,
        "taxonomy": "http://xbrl.frc.org.uk/fr/2019-01-01/core",
        "total_assets_less_current_liabilities": Decimal(3887),
        "turnover_gross_operating_revenue": None,
        "error": None,
        "zip_url": None,
    },
    {
        "administrative_expenses": None,
        "average_number_employees_during_period": Decimal(2),
        "balance_sheet_date": date.fromisoformat("2022-09-30"),
        "called_up_share_capital": Decimal(2),
        "cash_bank_in_hand": Decimal(1624),
        "companies_house_registered_number": "NI682066",
        "company_dormant": False,
        "company_id": "NI682066",
        "cost_sales": None,
        "creditors_due_after_one_year": None,
        "creditors_due_within_one_year": None,
        "current_assets": Decimal(21257),
        "date": date.fromisoformat("2022-09-30"),
        "debtors": Decimal(19633),
        "depreciation_other_amounts_written_off_tangible_intangible_fixed_assets": None,
        "entity_current_legal_name": "Castlehill Pension Trustees Limited",
        "file_type": "html",
        "gross_profit_loss": None,
        "net_assets_liabilities_including_pension_asset_liability": Decimal(8382),
        "net_current_assets_liabilities": Decimal(6982),
        "operating_profit_loss": None,
        "other_operating_charges_format2": None,
        "other_operating_income": None,
        "period_end": date.fromisoformat("2022-09-30"),
        "period_start": date.fromisoformat("2022-09-30"),
        "profit_loss_account_reserve": Decimal(8380),
        "profit_loss_for_period": None,
        "profit_loss_on_ordinary_activities_before_tax": None,
        "raw_materials_consumables": None,
        "run_code": "Prod223_3384",
        "shareholder_funds": Decimal(2),
        "staff_costs": None,
        "tangible_fixed_assets": Decimal(1400),
        "tax_on_profit_or_loss_on_ordinary_activities": None,
        "taxonomy": "http://xbrl.frc.org.uk/fr/2021-01-01/core",
        "total_assets_less_current_liabilities": Decimal(8382),
        "turnover_gross_operating_revenue": None,
        "error": None,
        "zip_url": None,
    },
    {
        "administrative_expenses": None,
        "average_number_employees_during_period": Decimal(2),
        "balance_sheet_date": date.fromisoformat("2022-09-30"),
        "called_up_share_capital": None,
        "cash_bank_in_hand": None,
        "companies_house_registered_number": "NI682066",
        "company_dormant": False,
        "company_id": "NI682066",
        "cost_sales": None,
        "creditors_due_after_one_year": None,
        "creditors_due_within_one_year": None,
        "current_assets": None,
        "date": date.fromisoformat("2022-09-30"),
        "debtors": None,
        "depreciation_other_amounts_written_off_tangible_intangible_fixed_assets": None,
        "entity_current_legal_name": "Castlehill Pension Trustees Limited",
        "file_type": "html",
        "gross_profit_loss": None,
        "net_assets_liabilities_including_pension_asset_liability": None,
        "net_current_assets_liabilities": None,
        "operating_profit_loss": None,
        "other_operating_charges_format2": None,
        "other_operating_income": None,
        "period_end": date.fromisoformat("2021-09-01"),
        "period_start": date.fromisoformat("2021-09-01"),
        "profit_loss_account_reserve": None,
        "profit_loss_for_period": None,
        "profit_loss_on_ordinary_activities_before_tax": None,
        "raw_materials_consumables": None,
        "run_code": "Prod223_3384",
        "shareholder_funds": None,
        "staff_costs": None,
        "tangible_fixed_assets": Decimal(1750),
        "tax_on_profit_or_loss_on_ordinary_activities": None,
        "taxonomy": "http://xbrl.frc.org.uk/fr/2021-01-01/core",
        "total_assets_less_current_liabilities": None,
        "turnover_gross_operating_revenue": None,
        "error": None,
        "zip_url": None,
    },
    {
        "administrative_expenses": None,
        "average_number_employees_during_period": Decimal(0),
        "balance_sheet_date": date.fromisoformat("2022-05-31"),
        "called_up_share_capital": None,
        "cash_bank_in_hand": None,
        "companies_house_registered_number": "OC437536",
        "company_dormant": True,
        "company_id": "OC437536",
        "cost_sales": None,
        "creditors_due_after_one_year": None,
        "creditors_due_within_one_year": None,
        "current_assets": None,
        "date": date.fromisoformat("2022-05-31"),
        "debtors": None,
        "depreciation_other_amounts_written_off_tangible_intangible_fixed_assets": None,
        "entity_current_legal_name": "HARLING FARM LLP",
        "file_type": "html",
        "gross_profit_loss": None,
        "net_assets_liabilities_including_pension_asset_liability": None,
        "net_current_assets_liabilities": None,
        "operating_profit_loss": None,
        "other_operating_charges_format2": None,
        "other_operating_income": None,
        "period_end": None,
        "period_start": None,
        "profit_loss_account_reserve": None,
        "profit_loss_for_period": None,
        "profit_loss_on_ordinary_activities_before_tax": None,
        "raw_materials_consumables": None,
        "run_code": "Prod223_3384",
        "shareholder_funds": None,
        "staff_costs": None,
        "tangible_fixed_assets": None,
        "tax_on_profit_or_loss_on_ordinary_activities": None,
        "taxonomy": "http://xbrl.frc.org.uk/fr/2021-01-01/core",
        "total_assets_less_current_liabilities": None,
        "turnover_gross_operating_revenue": None,
        "error": None,
        "zip_url": None,
    },
    {
        "administrative_expenses": None,
        "average_number_employees_during_period": Decimal(2),
        "balance_sheet_date": date.fromisoformat("2022-07-31"),
        "called_up_share_capital": None,
        "cash_bank_in_hand": Decimal(3057),
        "companies_house_registered_number": "OC438238",
        "company_dormant": False,
        "company_id": "OC438238",
        "cost_sales": None,
        "creditors_due_after_one_year": None,
        "creditors_due_within_one_year": None,
        "current_assets": Decimal(3507),
        "date": date.fromisoformat("2022-07-31"),
        "debtors": Decimal(450),
        "depreciation_other_amounts_written_off_tangible_intangible_fixed_assets": None,
        "entity_current_legal_name": "WESTERGAARD-WAKE LLP",
        "file_type": "html",
        "gross_profit_loss": None,
        "net_assets_liabilities_including_pension_asset_liability": Decimal(155318),
        "net_current_assets_liabilities": Decimal(3507),
        "operating_profit_loss": None,
        "other_operating_charges_format2": None,
        "other_operating_income": None,
        "period_end": date.fromisoformat("2022-07-31"),
        "period_start": date.fromisoformat("2022-07-31"),
        "profit_loss_account_reserve": None,
        "profit_loss_for_period": None,
        "profit_loss_on_ordinary_activities_before_tax": None,
        "raw_materials_consumables": None,
        "run_code": "Prod223_3384",
        "shareholder_funds": None,
        "staff_costs": None,
        "tangible_fixed_assets": Decimal(385000),
        "tax_on_profit_or_loss_on_ordinary_activities": None,
        "taxonomy": "http://xbrl.frc.org.uk/fr/2021-01-01/core",
        "total_assets_less_current_liabilities": Decimal(388507),
        "turnover_gross_operating_revenue": None,
        "error": None,
        "zip_url": None,
    },
    {
        "administrative_expenses": None,
        "average_number_employees_during_period": Decimal(2),
        "balance_sheet_date": date.fromisoformat("2022-07-31"),
        "called_up_share_capital": None,
        "cash_bank_in_hand": None,
        "companies_house_registered_number": "OC438238",
        "company_dormant": False,
        "company_id": "OC438238",
        "cost_sales": None,
        "creditors_due_after_one_year": None,
        "creditors_due_within_one_year": None,
        "current_assets": None,
        "date": date.fromisoformat("2022-07-31"),
        "debtors": None,
        "depreciation_other_amounts_written_off_tangible_intangible_fixed_assets": None,
        "entity_current_legal_name": "WESTERGAARD-WAKE LLP",
        "file_type": "html",
        "gross_profit_loss": None,
        "net_assets_liabilities_including_pension_asset_liability": None,
        "net_current_assets_liabilities": None,
        "operating_profit_loss": None,
        "other_operating_charges_format2": None,
        "other_operating_income": None,
        "period_end": date.fromisoformat("2021-07-06"),
        "period_start": date.fromisoformat("2021-07-06"),
        "profit_loss_account_reserve": None,
        "profit_loss_for_period": None,
        "profit_loss_on_ordinary_activities_before_tax": None,
        "raw_materials_consumables": None,
        "run_code": "Prod223_3384",
        "shareholder_funds": None,
        "staff_costs": None,
        "tangible_fixed_assets": None,
        "tax_on_profit_or_loss_on_ordinary_activities": None,
        "taxonomy": "http://xbrl.frc.org.uk/fr/2021-01-01/core",
        "total_assets_less_current_liabilities": None,
        "turnover_gross_operating_revenue": None,
        "error": None,
        "zip_url": None,
    },
    {
        "administrative_expenses": None,
        "average_number_employees_during_period": Decimal(4),
        "balance_sheet_date": date.fromisoformat("2023-01-31"),
        "called_up_share_capital": None,
        "cash_bank_in_hand": Decimal(6400),
        "companies_house_registered_number": "SC720321",
        "company_dormant": False,
        "company_id": "SC720321",
        "cost_sales": None,
        "creditors_due_after_one_year": None,
        "creditors_due_within_one_year": None,
        "current_assets": Decimal(19321),
        "date": date.fromisoformat("2023-01-31"),
        "debtors": Decimal(12921),
        "depreciation_other_amounts_written_off_tangible_intangible_fixed_assets": None,
        "entity_current_legal_name": "S&C Electrical and Plumbing Ltd",
        "file_type": "html",
        "gross_profit_loss": None,
        "net_assets_liabilities_including_pension_asset_liability": Decimal(-22737),
        "net_current_assets_liabilities": Decimal(-22780),
        "operating_profit_loss": None,
        "other_operating_charges_format2": None,
        "other_operating_income": None,
        "period_end": date.fromisoformat("2023-01-31"),
        "period_start": date.fromisoformat("2023-01-31"),
        "profit_loss_account_reserve": Decimal(-22737),
        "profit_loss_for_period": None,
        "profit_loss_on_ordinary_activities_before_tax": None,
        "raw_materials_consumables": None,
        "run_code": "Prod223_3384",
        "shareholder_funds": Decimal(-22737),
        "staff_costs": None,
        "tangible_fixed_assets": Decimal(24016),
        "tax_on_profit_or_loss_on_ordinary_activities": None,
        "taxonomy": "http://xbrl.frc.org.uk/fr/2021-01-01/core",
        "total_assets_less_current_liabilities": Decimal(1236),
        "turnover_gross_operating_revenue": None,
        "error": None,
        "zip_url": None,
    },
    {
        "administrative_expenses": None,
        "average_number_employees_during_period": Decimal(4),
        "balance_sheet_date": date.fromisoformat("2023-01-31"),
        "called_up_share_capital": None,
        "cash_bank_in_hand": None,
        "companies_house_registered_number": "SC720321",
        "company_dormant": False,
        "company_id": "SC720321",
        "cost_sales": None,
        "creditors_due_after_one_year": None,
        "creditors_due_within_one_year": None,
        "current_assets": None,
        "date": date.fromisoformat("2023-01-31"),
        "debtors": None,
        "depreciation_other_amounts_written_off_tangible_intangible_fixed_assets": None,
        "entity_current_legal_name": "S&C Electrical and Plumbing Ltd",
        "file_type": "html",
        "gross_profit_loss": None,
        "net_assets_liabilities_including_pension_asset_liability": None,
        "net_current_assets_liabilities": None,
        "operating_profit_loss": None,
        "other_operating_charges_format2": None,
        "other_operating_income": None,
        "period_end": date.fromisoformat("2022-01-18"),
        "period_start": date.fromisoformat("2022-01-18"),
        "profit_loss_account_reserve": None,
        "profit_loss_for_period": None,
        "profit_loss_on_ordinary_activities_before_tax": None,
        "raw_materials_consumables": None,
        "run_code": "Prod223_3384",
        "shareholder_funds": None,
        "staff_costs": None,
        "tangible_fixed_assets": None,
        "tax_on_profit_or_loss_on_ordinary_activities": None,
        "taxonomy": "http://xbrl.frc.org.uk/fr/2021-01-01/core",
        "total_assets_less_current_liabilities": None,
        "turnover_gross_operating_revenue": None,
        "error": None,
        "zip_url": None,
    },
    {
        "administrative_expenses": None,
        "average_number_employees_during_period": Decimal(0),
        "balance_sheet_date": date.fromisoformat("2023-02-28"),
        "called_up_share_capital": None,
        "cash_bank_in_hand": None,
        "companies_house_registered_number": "SC722766",
        "company_dormant": False,
        "company_id": "SC722766",
        "cost_sales": None,
        "creditors_due_after_one_year": None,
        "creditors_due_within_one_year": None,
        "current_assets": Decimal(1),
        "date": date.fromisoformat("2023-02-28"),
        "debtors": None,
        "depreciation_other_amounts_written_off_tangible_intangible_fixed_assets": None,
        "entity_current_legal_name": "G49SY LIMITED",
        "file_type": "html",
        "gross_profit_loss": None,
        "net_assets_liabilities_including_pension_asset_liability": Decimal(1),
        "net_current_assets_liabilities": Decimal(1),
        "operating_profit_loss": None,
        "other_operating_charges_format2": None,
        "other_operating_income": None,
        "period_end": date.fromisoformat("2023-02-28"),
        "period_start": date.fromisoformat("2023-02-28"),
        "profit_loss_account_reserve": None,
        "profit_loss_for_period": None,
        "profit_loss_on_ordinary_activities_before_tax": None,
        "raw_materials_consumables": None,
        "run_code": "Prod223_3384",
        "shareholder_funds": Decimal(1),
        "staff_costs": None,
        "tangible_fixed_assets": None,
        "tax_on_profit_or_loss_on_ordinary_activities": None,
        "taxonomy": "http://xbrl.frc.org.uk/fr/2019-01-01/core",
        "total_assets_less_current_liabilities": Decimal(1),
        "turnover_gross_operating_revenue": None,
        "error": None,
        "zip_url": None,
    },
)

BASE_DIR = pathlib.Path(__file__).resolve().parent


def get_expected_data(zip_url: str | None) -> tuple[dict[str, typing.Any], ...]:
    return tuple({**row, "zip_url": zip_url} for row in expected_data)


@pytest.fixture
def mock_companies_house_daily_zip(httpx_mock: pytest_httpx.HTTPXMock) -> None:
    with pathlib.Path.open(BASE_DIR / "fixtures/Accounts_Bulk_Data-2023-03-02.zip", "rb") as f:
        content = f.read()
        httpx_mock.add_response(
            is_reusable=True,
            url="https://download.companieshouse.gov.uk/Accounts_Bulk_Data-2023-03-02.zip",
            content=content,
            headers={
                "etag": '"the-tag"',
                "content-range": f"0-{len(content) - 1}/{len(content)}",
                "content-length": str(len(content)),
            },
        )


@pytest.fixture
def mock_companies_house_monthly_zip(httpx_mock: pytest_httpx.HTTPXMock) -> None:
    with pathlib.Path.open(BASE_DIR / "fixtures/Accounts_Bulk_Data-2023-03-02.zip", "rb") as f:
        content = f.read()
        httpx_mock.add_response(
            is_reusable=True,
            url="https://download.companieshouse.gov.uk/Accounts_Monthly_Data-July2022.zip",
            content=content,
            headers={
                "etag": '"the-tag"',
                "content-range": f"0-{len(content) - 1}/{len(content)}",
                "content-length": str(len(content)),
            },
        )


@pytest.fixture
def mock_companies_house_historic_zip_2008(httpx_mock: pytest_httpx.HTTPXMock) -> None:
    with pathlib.Path.open(BASE_DIR / "fixtures/Accounts_Bulk_Data-2023-03-02.zip", "rb") as f:
        content = f.read()
        httpx_mock.add_response(
            is_reusable=True,
            url="https://download.companieshouse.gov.uk/Accounts_Monthly_Data-JanuaryToDecember2008.zip",
            content=content,
            headers={
                "etag": '"the-tag"',
                "content-range": f"0-{len(content) - 1}/{len(content)}",
                "content-length": str(len(content)),
            },
        )


@pytest.fixture
def mock_companies_house_historic_zip_2009(httpx_mock: pytest_httpx.HTTPXMock) -> None:
    with pathlib.Path.open(BASE_DIR / "fixtures/Accounts_Bulk_Data-2023-03-02.zip", "rb") as f:
        content = f.read()
        httpx_mock.add_response(
            is_reusable=True,
            url="https://download.companieshouse.gov.uk/Accounts_Monthly_Data-JanToDec2009.zip",
            content=content,
            headers={
                "etag": '"the-tag"',
                "content-range": f"0-{len(content) - 1}/{len(content)}",
                "content-length": str(len(content)),
            },
        )


@pytest.fixture
def mock_companies_house_daily_zip_404(httpx_mock: pytest_httpx.HTTPXMock) -> None:
    with pathlib.Path.open(BASE_DIR / "fixtures/Accounts_Bulk_Data-2023-03-02.zip", "rb"):
        httpx_mock.add_response(
            is_reusable=True,
            url="https://download.companieshouse.gov.uk/does-not-exist.zip",
            status_code=404,
        )


@pytest.fixture
def mock_companies_house_daily_html(httpx_mock: pytest_httpx.HTTPXMock) -> None:
    httpx_mock.add_response(
        is_reusable=True,
        url="https://download.companieshouse.gov.uk/en_accountsdata.html",
        content=b"""
            <a href="Accounts_Bulk_Data-2023-03-02.zip">Link</a>
            <a href="does-not-exist.zip">Link</a>
        """,
    )


@pytest.fixture
def mock_companies_house_monthly_html(httpx_mock: pytest_httpx.HTTPXMock) -> None:
    httpx_mock.add_response(
        is_reusable=True,
        url="https://download.companieshouse.gov.uk/en_monthlyaccountsdata.html",
        content=b"""
            <a href="Accounts_Monthly_Data-July2022.zip">Link</a>
            <a href="does-not-exist.zip">Link</a>
        """,
    )


@pytest.fixture
def mock_companies_house_historic_html(httpx_mock: pytest_httpx.HTTPXMock) -> None:
    httpx_mock.add_response(
        is_reusable=True,
        url="https://download.companieshouse.gov.uk/historicmonthlyaccountsdata.html",
        content=b"""
            <a href="Accounts_Monthly_Data-JanuaryToDecember2008.zip">Link</a>
            <a href="Accounts_Monthly_Data-JanToDec2009.zip">Link</a>
            <a href="does-not-exist.zip">Link</a>
        """,
    )


@pytest.fixture
def mock_companies_house_invalid_inner_zip(httpx_mock: pytest_httpx.HTTPXMock) -> None:
    with pathlib.Path.open(BASE_DIR / "fixtures/Accounts_Bulk_Data-2025-05-03.zip", "rb") as f:
        content = f.read()
        httpx_mock.add_response(
            is_reusable=True,
            url="https://download.companieshouse.gov.uk/Accounts_Bulk_Data-2025-05-03.zip",
            content=content,
            headers={
                "etag": '"the-tag"',
                "content-range": f"0-{len(content) - 1}/{len(content)}",
                "content-length": str(len(content)),
            },
        )


@pytest.mark.usefixtures("mock_companies_house_daily_zip")
@pytest.mark.benchmark(group="TestSteamReadXbrlZip", warmup=True)
class TestSteamReadXbrlZip:
    @staticmethod
    def test_stream_read_xbrl_zip() -> None:
        with (
            httpx.stream("GET", "https://download.companieshouse.gov.uk/Accounts_Bulk_Data-2023-03-02.zip") as r,
            stream_read_xbrl_zip(r.iter_bytes(chunk_size=65536)) as (columns, rows),
        ):
            assert tuple(dict(zip(columns, row, strict=True)) for row in rows) == get_expected_data(None)

    @staticmethod
    def test_bench_stream_read_xbrl_zip(benchmark: pytest_benchmark.fixture.BenchmarkFixture) -> None:
        with httpx.stream("GET", "https://download.companieshouse.gov.uk/Accounts_Bulk_Data-2023-03-02.zip") as r:
            benchmark(stream_read_xbrl_zip, r.iter_bytes(chunk_size=65536))


@pytest.mark.usefixtures("mock_companies_house_invalid_inner_zip")
@pytest.mark.benchmark(group="TestSkipInvalidFiles", warmup=True)
class TestSkipInvalidFiles:
    @staticmethod
    def test_skip_invalid_files() -> None:
        with (
            httpx.stream("GET", "https://download.companieshouse.gov.uk/Accounts_Bulk_Data-2025-05-03.zip") as r,
            stream_read_xbrl_zip(r.iter_bytes(chunk_size=65536)) as (columns, rows),
        ):
            assert tuple(dict(zip(columns, row, strict=True)) for row in rows) != get_expected_data(None)

    @staticmethod
    def test_bench_skip_invalid_files(benchmark: pytest_benchmark.fixture.BenchmarkFixture) -> None:
        with httpx.stream("GET", "https://download.companieshouse.gov.uk/Accounts_Bulk_Data-2025-05-03.zip") as r:
            benchmark(stream_read_xbrl_zip, r.iter_bytes(chunk_size=65536))


@pytest.mark.usefixtures(
    "mock_companies_house_daily_zip",
    "mock_companies_house_daily_html",
    "mock_companies_house_monthly_html",
    "mock_companies_house_monthly_zip",
    "mock_companies_house_historic_html",
    "mock_companies_house_historic_zip_2008",
    "mock_companies_house_historic_zip_2009",
)
@pytest.mark.httpx_mock(assert_all_responses_were_requested=False)
@pytest.mark.benchmark(group="TestStreamReadXbrlSync", warmup=False)
class TestStreamReadXbrlSync:
    @staticmethod
    def test_stream_read_xbrl_sync_default() -> None:
        with stream_read_xbrl_sync() as (columns, date_range_and_rows):
            assert tuple(
                (date_range, tuple(dict(zip(columns, row, strict=True)) for row in rows))
                for (date_range, rows) in date_range_and_rows
            ) == (
                (
                    (date(2008, 1, 1), date(2008, 12, 31)),
                    get_expected_data(
                        "https://download.companieshouse.gov.uk/Accounts_Monthly_Data-JanuaryToDecember2008.zip"
                    ),
                ),
                (
                    (date(2009, 1, 1), date(2009, 12, 31)),
                    get_expected_data("https://download.companieshouse.gov.uk/Accounts_Monthly_Data-JanToDec2009.zip"),
                ),
                (
                    (date(2022, 7, 1), date(2022, 7, 31)),
                    get_expected_data("https://download.companieshouse.gov.uk/Accounts_Monthly_Data-July2022.zip"),
                ),
                (
                    (date(2023, 3, 2), date(2023, 3, 2)),
                    get_expected_data("https://download.companieshouse.gov.uk/Accounts_Bulk_Data-2023-03-02.zip"),
                ),
            )

    @staticmethod
    def test_stream_read_xbrl_sync_not_end_of_month() -> None:
        with stream_read_xbrl_sync(date(2022, 7, 30)) as (columns, date_range_and_rows):
            assert tuple(
                (date_range, tuple(dict(zip(columns, row, strict=True)) for row in rows))
                for (date_range, rows) in date_range_and_rows
            ) == (
                (
                    (date(2022, 7, 1), date(2022, 7, 31)),
                    get_expected_data("https://download.companieshouse.gov.uk/Accounts_Monthly_Data-July2022.zip"),
                ),
                (
                    (date(2023, 3, 2), date(2023, 3, 2)),
                    get_expected_data("https://download.companieshouse.gov.uk/Accounts_Bulk_Data-2023-03-02.zip"),
                ),
            )

    @staticmethod
    def test_stream_read_xbrl_sync_end_of_month() -> None:
        with stream_read_xbrl_sync(date(2022, 7, 31)) as (columns, date_range_and_rows):
            assert tuple(
                (date_range, tuple(dict(zip(columns, row, strict=True)) for row in rows))
                for (date_range, rows) in date_range_and_rows
            ) == (
                (
                    (date(2023, 3, 2), date(2023, 3, 2)),
                    get_expected_data("https://download.companieshouse.gov.uk/Accounts_Bulk_Data-2023-03-02.zip"),
                ),
            )

    @staticmethod
    def _exhaust_stream(date: date) -> None:
        """Helper function to run the full stream generation."""
        with stream_read_xbrl_sync(date) as (_columns, date_range_and_rows):
            for _date_range, rows in date_range_and_rows:
                for _row in rows:
                    pass

    @staticmethod
    def test_bench_stream_read_xbrl_sync_default(benchmark: pytest_benchmark.fixture.BenchmarkFixture) -> None:
        benchmark(TestStreamReadXbrlSync._exhaust_stream, date(MINYEAR, 1, 1))

    @staticmethod
    def test_bench_stream_read_xbrl_sync_not_end_of_month(benchmark: pytest_benchmark.fixture.BenchmarkFixture) -> None:
        benchmark(TestStreamReadXbrlSync._exhaust_stream, date(2022, 7, 30))

    @staticmethod
    def test_bench_stream_read_xbrl_sync_end_of_month(benchmark: pytest_benchmark.fixture.BenchmarkFixture) -> None:
        benchmark(TestStreamReadXbrlSync._exhaust_stream, date(2022, 7, 31))


@pytest.mark.usefixtures(
    "mock_companies_house_daily_zip",
    "mock_companies_house_daily_html",
    "mock_companies_house_monthly_html",
    "mock_companies_house_monthly_zip",
    "mock_companies_house_historic_html",
    "mock_companies_house_historic_zip_2008",
    "mock_companies_house_historic_zip_2009",
)
@pytest.mark.httpx_mock(assert_all_responses_were_requested=False)
@pytest.mark.benchmark(group="TestStreamReadXbrlSyncS3Csv", warmup=True)
class TestStreamReadXbrlSyncS3Csv:
    @staticmethod
    @mock_aws
    def test_stream_read_xbrl_sync_s3_csv_fetches_all_files_if_bucket_empty() -> None:
        region_name: typing.Final = "eu-west-2"
        bucket_name = "my-bucket"
        key_prefix = "my-prefix/"  # Would usually end in a forward slash

        s3_client = boto3.client("s3", region_name=region_name)
        s3_client.create_bucket(
            Bucket=bucket_name,
            CreateBucketConfiguration={
                "LocationConstraint": region_name,
            },
        )

        stream_read_xbrl_sync_s3_csv(s3_client, bucket_name, key_prefix)

        expected_data_str = [
            {key: str(value) if value is not None else "" for key, value in row.items()}
            for row in get_expected_data("https://download.companieshouse.gov.uk/Accounts_Monthly_Data-July2022.zip")
        ]

        assert expected_data_str == list(
            csv.DictReader(
                s3_client
                .get_object(Bucket=bucket_name, Key=f"{key_prefix}2022-07-01--2022-07-31.csv")["Body"]
                .read()
                .decode()
                .splitlines()
            )
        )

        expected_data_str = [
            {key: str(value) if value is not None else "" for key, value in row.items()}
            for row in get_expected_data("https://download.companieshouse.gov.uk/Accounts_Bulk_Data-2023-03-02.zip")
        ]

        assert expected_data_str == list(
            csv.DictReader(
                s3_client
                .get_object(Bucket=bucket_name, Key=f"{key_prefix}2023-03-02--2023-03-02.csv")["Body"]
                .read()
                .decode()
                .splitlines()
            )
        )

    @staticmethod
    @mock_aws
    def test_stream_read_xbrl_sync_s3_csv_leaves_existing_files_alone() -> None:
        region_name: typing.Final = "eu-west-2"
        bucket_name = "my-bucket"
        key_prefix = "my-prefix/"  # Would usually end in a forward slash

        s3_client = boto3.client("s3", region_name=region_name)
        s3_client.create_bucket(
            Bucket=bucket_name,
            CreateBucketConfiguration={
                "LocationConstraint": region_name,
            },
        )

        s3_client.put_object(
            Bucket=bucket_name, Key=f"{key_prefix}2022-07-01--2022-07-31.csv", Body="should-not-be-overwritten"
        )

        stream_read_xbrl_sync_s3_csv(s3_client, bucket_name, key_prefix)

        expected_data_str = [
            {key: str(value) if value is not None else "" for key, value in row.items()}
            for row in get_expected_data("https://download.companieshouse.gov.uk/Accounts_Bulk_Data-2023-03-02.zip")
        ]

        assert (
            s3_client.get_object(Bucket=bucket_name, Key=f"{key_prefix}2022-07-01--2022-07-31.csv")["Body"].read()
            == b"should-not-be-overwritten"
        )
        assert expected_data_str == list(
            csv.DictReader(
                s3_client
                .get_object(Bucket=bucket_name, Key=f"{key_prefix}2023-03-02--2023-03-02.csv")["Body"]
                .read()
                .decode()
                .splitlines()
            )
        )

    @staticmethod
    @mock_aws
    def test_bench_stream_read_xbrl_sync_s3_csv(benchmark: pytest_benchmark.fixture.BenchmarkFixture) -> None:
        region_name: typing.Final = "eu-west-2"
        bucket_name = "my-bucket"
        key_prefix = "my-prefix/"  # Would usually end in a forward slash

        s3_client = boto3.client("s3", region_name=region_name)
        s3_client.create_bucket(
            Bucket=bucket_name,
            CreateBucketConfiguration={
                "LocationConstraint": region_name,
            },
        )
        benchmark(stream_read_xbrl_sync_s3_csv, s3_client, bucket_name, key_prefix)


@pytest.mark.usefixtures("mock_companies_house_historic_zip_2008")
@pytest.mark.benchmark(group="TestDebug")
@mock_aws
class TestDebug:
    @staticmethod
    def test_debug() -> None:
        # Just asserts it doesn't explode
        with tempfile.TemporaryDirectory() as directory:
            stream_read_xbrl_debug(
                "https://download.companieshouse.gov.uk/Accounts_Monthly_Data-JanuaryToDecember2008.zip",
                "Prod223_3384",
                "09355500",
                date.fromisoformat("2022-12-31"),
                debug_cache_folder=directory,
            )

    @staticmethod
    def test_bench_debug(benchmark: pytest_benchmark.fixture.BenchmarkFixture) -> None:
        with tempfile.TemporaryDirectory() as directory:
            benchmark(
                stream_read_xbrl_debug,
                "https://download.companieshouse.gov.uk/Accounts_Monthly_Data-JanuaryToDecember2008.zip",
                "Prod223_3384",
                "09355500",
                date.fromisoformat("2022-12-31"),
                debug_cache_folder=directory,
            )


def test_entity_current_legal_name_in_span() -> None:
    html = b"""
        <html>
        <ix:nonnumeric name="c:EntityCurrentLegalOrRegisteredName" xmlns:ix="http://www.xbrl.org/2013/inlineXBRL">
            <span>The name</span>
        </ix:nonnumeric>
        </html>
    """

    member_files = (
        (
            "Prod223_3383_00001346_20220930.html",
            datetime.now().astimezone(),
            0o600,
            ZIP_32,
            (html,),
        ),
    )
    with stream_read_xbrl_zip(stream_zip(member_files)) as (columns, rows):
        row = next(iter(rows))
        assert dict(zip(columns, row, strict=True))["entity_current_legal_name"] == "The name"


def test_employee_numbers_not_negative() -> None:
    html = b"""
        <html>
            <ix:nonfraction
                xmlns:ix="http://www.xbrl.org/2013/inlineXBRL"
                name="core:AverageNumberEmployeesDuringPeriod"
                format="ixt:numdotdecimal"
                decimals="0"
                sign="-">
                8
            </ix:nonfraction>
        </html>
    """

    member_files = (
        (
            "Prod223_3383_00001346_20220930.html",
            datetime.now().astimezone(),
            0o600,
            ZIP_32,
            (html,),
        ),
    )
    with stream_read_xbrl_zip(stream_zip(member_files)) as (columns, rows):
        row = next(iter(rows))
        correct_avg_num_employees = 8
        assert (
            dict(zip(columns, row, strict=True))["average_number_employees_during_period"] == correct_avg_num_employees
        )


def test_employee_numbers_numdotcomma() -> None:
    html = b"""
        <html>
            <ix:nonfraction
                xmlns:ix="http://www.xbrl.org/2013/inlineXBRL"
                name="core:AverageNumberEmployeesDuringPeriod"
                format="ixt:numdotcomma">
                8.00
            </ix:nonfraction>
        </html>
    """

    member_files = (
        (
            "Prod223_3383_00001346_20220930.html",
            datetime.now().astimezone(),
            0o600,
            ZIP_32,
            (html,),
        ),
    )
    with stream_read_xbrl_zip(stream_zip(member_files)) as (columns, rows):
        row = next(iter(rows))
        correct_avg_num_employees = 800
        assert (
            dict(zip(columns, row, strict=True))["average_number_employees_during_period"] == correct_avg_num_employees
        )


def test_date_in_format() -> None:
    html_1 = b"""
        <html>
            <ix:nonNumeric
                format="ixt2:datedaymonthyear"
                name="ns11:BalanceSheetDate"
                xmlns:ix="http://www.xbrl.org/2013/inlineXBRL">
                10.2.23
            </ix:nonNumeric>
        </html>
    """

    html_2 = b"""
        <html>
            <ix:nonNumeric
                format="ixt2:dateslasheu"
                name="ns11:BalanceSheetDate"
                xmlns:ix="http://www.xbrl.org/2013/inlineXBRL">
                10/2/23
            </ix:nonNumeric>
        </html>
    """

    html_3 = b"""
        <html>
            <ix:nonNumeric
                format="ixt2:datedoteu"
                name="ns11:BalanceSheetDate"
                xmlns:ix="http://www.xbrl.org/2013/inlineXBRL">
                10.2.23
            </ix:nonNumeric>
        </html>
    """

    base_file = (
        "Prod223_3383_00001346_20220930.html",
        datetime.now().astimezone(),
        0o600,
        ZIP_32,
    )

    member_files = (
        (*base_file, (html_1,)),
        (*base_file, (html_2,)),
        (*base_file, (html_3,)),
    )

    with stream_read_xbrl_zip(stream_zip(member_files)) as (columns, rows):
        assert tuple(dict(zip(columns, row, strict=True))["balance_sheet_date"] for row in rows) == (
            date.fromisoformat("2023-02-10"),
            date.fromisoformat("2023-02-10"),
            date.fromisoformat("2023-02-10"),
        )


def test_split_date() -> None:
    html = b"""
        <html>
            <ix:nonNumeric
                name="ns11:BalanceSheetDate"
                xmlns:ix="http://www.xbrl.org/2013/inlineXBRL">
                10 February 202<j>0</j>
            </ix:nonNumeric>
        </html>
    """

    member_files = (
        (
            "Prod223_3383_00001346_20220930.html",
            datetime.now().astimezone(),
            0o600,
            ZIP_32,
            (html,),
        ),
    )
    with stream_read_xbrl_zip(stream_zip(member_files)) as (columns, rows):
        row = next(iter(rows))
        assert dict(zip(columns, row, strict=True))["balance_sheet_date"] == date.fromisoformat("2020-02-10")


def test_date_with_whitespace() -> None:
    html = b"""
        <html>
            <ix:nonNumeric
                format="ixt2:datedaymonthyearen"
                name="ns11:BalanceSheetDate"
                xmlns:ix="http://www.xbrl.org/2013/inlineXBRL">
                10 Februar y 2020
            </ix:nonNumeric>
        </html>
    """

    member_files = (
        (
            "Prod223_3383_00001346_20220930.html",
            datetime.now().astimezone(),
            0o600,
            ZIP_32,
            (html,),
        ),
    )
    with stream_read_xbrl_zip(stream_zip(member_files)) as (columns, rows):
        row = next(iter(rows))
        assert dict(zip(columns, row, strict=True))["balance_sheet_date"] == date.fromisoformat("2020-02-10")


def test_date_with_exclude() -> None:
    html = b"""
        <html>
            <ix:nonNumeric
                format="ixt:datelonguk"
                name="ns11:BalanceSheetDate"
                xmlns:ix="http://www.xbrl.org/2013/inlineXBRL">
                <ix:exclude> 31 July 2017</ix:exclude><span style="display:none">31 July 2017</span>
            </ix:nonNumeric>
        </html>
    """

    member_files = (
        (
            "Prod223_3383_00001346_20220930.html",
            datetime.now().astimezone(),
            0o600,
            ZIP_32,
            (html,),
        ),
    )
    with stream_read_xbrl_zip(stream_zip(member_files)) as (columns, rows):
        row = next(iter(rows))
        assert dict(zip(columns, row, strict=True))["balance_sheet_date"] == date.fromisoformat("2017-07-31")


def test_date_with_incorrect_spelling() -> None:
    html = b"""
        <html>
            <ix:nonNumeric
                format="ixt2:datedaymonthyearen"
                name="ns11:BalanceSheetDate"
                xmlns:ix="http://www.xbrl.org/2013/inlineXBRL">
                31 Janaury 2017
            </ix:nonNumeric>
        </html>
    """

    member_files = (
        (
            "Prod223_3383_00001346_20220930.html",
            datetime.now().astimezone(),
            0o600,
            ZIP_32,
            (html,),
        ),
    )
    with stream_read_xbrl_zip(stream_zip(member_files)) as (columns, rows):
        row = next(iter(rows))
        assert dict(zip(columns, row, strict=True))["balance_sheet_date"] == date.fromisoformat("2017-01-31")


def test_date_with_suffix() -> None:
    html = b"""
        <html>
            <ix:nonNumeric
                format="ixt2:datedaymonthyearen"
                name="ns11:BalanceSheetDate"
                xmlns:ix="http://www.xbrl.org/2013/inlineXBRL">
                31st March 2017
            </ix:nonNumeric>
        </html>
    """

    member_files = (
        (
            "Prod223_3383_00001346_20220930.html",
            datetime.now().astimezone(),
            0o600,
            ZIP_32,
            (html,),
        ),
    )
    with stream_read_xbrl_zip(stream_zip(member_files)) as (columns, rows):
        row = next(iter(rows))
        assert dict(zip(columns, row, strict=True))["balance_sheet_date"] == date.fromisoformat("2017-03-31")


def test_date_with_capitalised_suffix() -> None:
    html = b"""
        <html>
            <ix:nonNumeric
                format="ixt2:datedaymonthyearen"
                name="ns11:BalanceSheetDate"
                xmlns:ix="http://www.xbrl.org/2013/inlineXBRL">
                31ST March 2017
            </ix:nonNumeric>
        </html>
    """

    member_files = (
        (
            "Prod223_3383_00001346_20220930.html",
            datetime.now().astimezone(),
            0o600,
            ZIP_32,
            (html,),
        ),
    )
    with stream_read_xbrl_zip(stream_zip(member_files)) as (columns, rows):
        row = next(iter(rows))
        assert dict(zip(columns, row, strict=True))["balance_sheet_date"] == date.fromisoformat("2017-03-31")


def test_parsing_error_captured_in_error_column() -> None:
    html = b"""
        <html>
            <ix:nonNumeric
                format="ixt2:datedaymonthyearen"
                name="ns11:BalanceSheetDate"
                xmlns:ix="http://www.xbrl.org/2013/inlineXBRL">
                31 ABCDEF 2018
            </ix:nonNumeric>
        </html>
    """

    member_files = (
        (
            "Prod223_3383_00001346_20220930.html",
            datetime.now().astimezone(),
            0o600,
            ZIP_32,
            (html,),
        ),
    )
    with stream_read_xbrl_zip(stream_zip(member_files)) as (columns, rows):
        row = next(iter(rows))
        assert dict(zip(columns, row, strict=True))["error"] == "Unknown string format: 31ABC2018"


def test_multi_valued_cell() -> None:
    html = b"""
        <html>
            <ix:resources xmlns:ix="http://www.xbrl.org/2008/inlineXBRL">
                <xbrli:context xmlns:xbrli="http://www.xbrl.org/2003/instance" id="FY31032024A">
                    <xbrli:entity>
                        <xbrli:identifier scheme=" http://www.companieshouse.gov.uk/">04799971</xbrli:identifier>
                    </xbrli:entity>
                    <xbrli:period>
                        <xbrli:instant>2024-03-31</xbrli:instant>
                    </xbrli:period>
                </xbrli:context>
            </ix:resources>
            <ix:nonfraction
                xmlns:ix="http://www.xbrl.org/2008/inlineXBRL"
                contextRef="FY31032024A"
                decimals="0"
                format="ixt2:numdotdecimal"
                name="core:CashBankOnHand"
                unitRef="GBP">
                228,726 750,000
            </ix:nonfraction>
        </html>
    """

    member_files = (
        (
            "Prod223_3383_00001346_20220930.html",
            datetime.now().astimezone(),
            0o600,
            ZIP_32,
            (html,),
        ),
    )
    with stream_read_xbrl_zip(stream_zip(member_files)) as (columns, rows):
        row = next(iter(rows))
        correct_cash_bank = 978726
        assert dict(zip(columns, row, strict=True))["cash_bank_in_hand"] == correct_cash_bank, dict(
            zip(columns, row, strict=True)
        )["cash_bank_in_hand"]


dashes = [
    "\u2013",  # En dash
    "\u2014",  # Em dash
]


@pytest.mark.parametrize("dash", dashes)
def test_parsing_decimal_dashes(dash: str) -> None:
    html = f"""
        <html>
            <ix:resources xmlns:ix="http://www.xbrl.org/2008/inlineXBRL">
                <xbrli:context xmlns:xbrli="http://www.xbrl.org/2003/instance" id="c-1">
                    <xbrli:entity>
                        <xbrli:identifier scheme="http://www.hmrc.gov.uk/">01849064</xbrli:identifier>
                    </xbrli:entity>
                    <xbrli:period>
                        <xbrli:startDate>2024-01-01</xbrli:startDate>
                        <xbrli:endDate>2024-12-31</xbrli:endDate>
                    </xbrli:period>
                </xbrli:context>
            </ix:resources>
            <ix:nonFraction
                xmlns:ix="http://www.xbrl.org/2013/inlineXBRL"
                unitRef="u-2"
                contextRef="c-1"
                decimals="0"
                name="core:TurnoverRevenue"
                format="ixt:zerodash">
                {dash}
            </ix:nonFraction>
        </html>
    """.encode()

    member_files = (
        (
            "Prod223_4046_01849064_20241231.html",
            datetime.now().astimezone(),
            0o600,
            ZIP_32,
            (html,),
        ),
    )
    with stream_read_xbrl_zip(stream_zip(member_files)) as (columns, rows):
        row = next(iter(rows))
        assert dict(zip(columns, row, strict=True))["turnover_gross_operating_revenue"] is None


def _taxonomy_from_namespaces(namespaces: tuple[str, ...], descendant_namespaces: tuple[str, ...] = ()) -> str:
    declarations = " ".join(f'xmlns:n{i}="{namespace}"' for i, namespace in enumerate(namespaces))
    descendant_declarations = " ".join(f'xmlns:d{i}="{namespace}"' for i, namespace in enumerate(descendant_namespaces))
    html = f"""
        <html xmlns:ix="http://www.xbrl.org/2013/inlineXBRL" {declarations}>
            <ix:nonNumeric {descendant_declarations} name="ns11:BalanceSheetDate">10 February 2023</ix:nonNumeric>
        </html>
    """.encode()

    member_files = (
        (
            "Prod223_3383_00001346_20220930.html",
            datetime.now().astimezone(),
            0o600,
            ZIP_32,
            (html,),
        ),
    )
    with stream_read_xbrl_zip(stream_zip(member_files)) as (columns, rows):
        row = next(iter(rows))
        taxonomy = dict(zip(columns, row, strict=True))["taxonomy"]
        assert isinstance(taxonomy, str)
        return taxonomy


taxonomies = [
    "http://www.xbrl.org/uk/fr/gaap/pt/2004-12-01",
    "http://www.xbrl.org/uk/gaap/core/2009-09-01",
    "http://xbrl.frc.org.uk/fr/2014-09-01/core",
    "http://xbrl.frc.org.uk/fr/2015-01-01/core",
    "http://xbrl.frc.org.uk/fr/2018-01-01/core",
    "http://xbrl.frc.org.uk/fr/2023-01-01/core",
    "http://xbrl.frc.org.uk/fr/2025-01-01/core",
]


@pytest.mark.parametrize("taxonomy", taxonomies)
def test_taxonomy_recognised(taxonomy: str) -> None:
    assert _taxonomy_from_namespaces((taxonomy,)) == taxonomy


def test_taxonomy_ignores_other_namespaces() -> None:
    taxonomy = "http://xbrl.frc.org.uk/fr/2025-01-01/core"
    assert (
        _taxonomy_from_namespaces((
            "http://xbrl.frc.org.uk/cd/2025-01-01/business",
            taxonomy,
            "http://xbrl.frc.org.uk/reports/2025-01-01/direp",
            "http://www.xbrl.org/2003/instance",
        ))
        == taxonomy
    )


lookalike_namespaces = [
    "http://xbrl.frc.org.uk/cd/2025-01-01/business",
    "http://xbrl.frc.org.uk/fr/2025-01-01/core/extra",
    "http://xbrl.frc.org.uk/fr/2025/core",
    "https://xbrl.frc.org.uk/fr/2025-01-01/core",
    "http://example.com/fr/2025-01-01/core",
]


@pytest.mark.parametrize("namespace", lookalike_namespaces)
def test_taxonomy_not_recognised(namespace: str) -> None:
    assert not _taxonomy_from_namespaces((namespace,))


def test_taxonomy_empty_when_no_namespaces() -> None:
    assert not _taxonomy_from_namespaces(())


def test_taxonomy_multiple_namespaces_sorted() -> None:
    # Declared out of order to check the result does not depend on declaration order
    assert (
        _taxonomy_from_namespaces((
            "http://xbrl.frc.org.uk/fr/2024-01-01/core",
            "http://www.xbrl.org/uk/gaap/core/2009-09-01",
            "http://xbrl.frc.org.uk/fr/2020-01-01/core",
        ))
        == "http://www.xbrl.org/uk/gaap/core/2009-09-01;"
        "http://xbrl.frc.org.uk/fr/2020-01-01/core;"
        "http://xbrl.frc.org.uk/fr/2024-01-01/core"
    )


def test_taxonomy_declared_on_descendant_element() -> None:
    # Some inline XBRL filings declare the core namespace on an ix element rather than on the root
    taxonomy = "http://xbrl.frc.org.uk/fr/2025-01-01/core"
    assert _taxonomy_from_namespaces((), (taxonomy,)) == taxonomy


def test_taxonomy_root_and_descendant_namespaces_combined() -> None:
    assert (
        _taxonomy_from_namespaces(
            ("http://www.xbrl.org/uk/gaap/core/2009-09-01",),
            ("http://xbrl.frc.org.uk/fr/2024-01-01/core",),
        )
        == "http://www.xbrl.org/uk/gaap/core/2009-09-01;http://xbrl.frc.org.uk/fr/2024-01-01/core"
    )


def test_taxonomy_same_namespace_on_root_and_descendant_not_duplicated() -> None:
    taxonomy = "http://xbrl.frc.org.uk/fr/2024-01-01/core"
    assert _taxonomy_from_namespaces((taxonomy,), (taxonomy,)) == taxonomy


def test_taxonomy_descendant_lookalike_not_recognised() -> None:
    assert not _taxonomy_from_namespaces((), ("https://xbrl.frc.org.uk/fr/2025-01-01/core",))
