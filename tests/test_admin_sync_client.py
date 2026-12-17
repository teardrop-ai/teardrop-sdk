"""Tests for AdminTeardropClient sync facade delegation."""

from __future__ import annotations

from unittest.mock import AsyncMock, patch

from teardrop.client._admin_sync import AdminTeardropClient
from teardrop.models import (
    A2AAgentDeletedResponse,
    A2AAgentListItem,
    A2AAgentResponse,
    AdminCreateA2AAgentRequest,
    AdminCreateClientCredentialsRequest,
    AdminCreateOrgRequest,
    AdminCreateUserRequest,
    AdminMemoryListResponse,
    AdminMemoryPurgeResponse,
    AdminTopupRequest,
    AdminTopupResponse,
    ChargeReconciliationResponse,
    CreateClientCredentialsResponse,
    CreateOrgResponse,
    CreateUserResponse,
    DiscoveryFunnelResponse,
    MachineFunnelResponse,
    McpServerResponse,
    OrgSpendingConfigResponse,
    OrgTool,
    PendingSettlementsResponse,
    RevenueSummaryResponse,
    SettlementRetryResponse,
    SpendingConfigUpdate,
    TelemetryCompletenessResponse,
    ToolPricingDeleteResponse,
    ToolPricingOverrideRequest,
    ToolPricingOverrideResponse,
    UsageSummary,
)


class TestAdminSyncContextManager:
    def test_enter_exit_does_not_crash(self):
        with AdminTeardropClient("http://test", token="tok.en.sig") as admin:
            assert admin._portal is not None
        assert admin._portal is None

    def test_close_without_context_manager(self):
        admin = AdminTeardropClient("http://test", token="tok.en.sig")
        admin.close()
        assert admin._portal is None


class TestAdminSyncDelegation:
    # ── A2A ───────────────────────────────────────────────────────────────────

    def test_admin_add_a2a_agent(self):
        result = A2AAgentResponse(
            id="ta-1",
            org_id="org-1",
            agent_url="https://agent.dev",
            max_cost_usdc=0,
            require_x402=False,
            jwt_forward=False,
        )
        with AdminTeardropClient("http://test", token="tok.en.sig") as admin:
            with patch.object(
                admin._async, "admin_add_a2a_agent", new=AsyncMock(return_value=result)
            ) as mock:
                req = AdminCreateA2AAgentRequest(org_id="org-1", agent_url="https://agent.dev")
                assert admin.admin_add_a2a_agent(req) == result
                mock.assert_awaited_once_with(req)

    def test_admin_delete_a2a_agent(self):
        result = A2AAgentDeletedResponse(deleted="ta-1")
        with AdminTeardropClient("http://test", token="tok.en.sig") as admin:
            with patch.object(
                admin._async, "admin_delete_a2a_agent", new=AsyncMock(return_value=result)
            ) as mock:
                assert admin.admin_delete_a2a_agent("ta-1") == result
                mock.assert_awaited_once_with("ta-1")

    def test_admin_list_a2a_agents(self):
        result = [
            A2AAgentListItem(
                id="ta-1",
                org_id="org-1",
                agent_url="https://agent.dev",
                max_cost_usdc=0,
                require_x402=False,
                jwt_forward=False,
            )
        ]
        with AdminTeardropClient("http://test", token="tok.en.sig") as admin:
            with patch.object(
                admin._async, "admin_list_a2a_agents", new=AsyncMock(return_value=result)
            ) as mock:
                assert admin.admin_list_a2a_agents("org-1") == result
                mock.assert_awaited_once_with("org-1")

    # ── Billing ───────────────────────────────────────────────────────────────

    def test_admin_get_pending_settlements(self):
        result = PendingSettlementsResponse(items=[])
        with AdminTeardropClient("http://test", token="tok.en.sig") as admin:
            with patch.object(
                admin._async,
                "admin_get_pending_settlements",
                new=AsyncMock(return_value=result),
            ) as mock:
                assert admin.admin_get_pending_settlements(status="pending", limit=10) == result
                mock.assert_awaited_once_with(status="pending", limit=10)

    def test_admin_retry_settlement(self):
        result = SettlementRetryResponse(settlement_id="s-1", status="pending")
        with AdminTeardropClient("http://test", token="tok.en.sig") as admin:
            with patch.object(
                admin._async, "admin_retry_settlement", new=AsyncMock(return_value=result)
            ) as mock:
                assert admin.admin_retry_settlement("s-1") == result
                mock.assert_awaited_once_with("s-1")

    def test_admin_get_revenue(self):
        result = RevenueSummaryResponse(total_settlements=1, total_revenue_usdc=1000)
        with AdminTeardropClient("http://test", token="tok.en.sig") as admin:
            with patch.object(
                admin._async, "admin_get_revenue", new=AsyncMock(return_value=result)
            ) as mock:
                assert admin.admin_get_revenue(start="2026-01-01") == result
                mock.assert_awaited_once_with(start="2026-01-01", end=None)

    def test_admin_get_charge_reconciliation(self):
        result = ChargeReconciliationResponse(
            start="2026-07-17T00:00:00Z",
            end="2026-07-18T00:00:00Z",
            ok=True,
            checks=[],
            legacy_revenue_usdc=10,
            ledger_revenue_usdc=10,
            ledger_mcp_revenue_usdc=5,
        )
        with AdminTeardropClient("http://test", token="tok.en.sig") as admin:
            with patch.object(
                admin._async,
                "admin_get_charge_reconciliation",
                new=AsyncMock(return_value=result),
            ) as mock:
                assert admin.admin_get_charge_reconciliation(start="2026-07-17T00:00:00Z") == result
                mock.assert_awaited_once_with(start="2026-07-17T00:00:00Z", end=None)

    def test_admin_topup_credits(self):
        result = AdminTopupResponse(org_id="org-1", amount_usdc=1000, new_balance_usdc=2000)
        with AdminTeardropClient("http://test", token="tok.en.sig") as admin:
            with patch.object(
                admin._async, "admin_topup_credits", new=AsyncMock(return_value=result)
            ) as mock:
                req = AdminTopupRequest(org_id="org-1", amount_usdc=1000)
                assert admin.admin_topup_credits(req) == result
                mock.assert_awaited_once_with(req)

    # ── Identity ──────────────────────────────────────────────────────────────

    def test_admin_create_client_credentials(self):
        result = CreateClientCredentialsResponse(
            client_id="cid-1",
            client_secret="sec",
            org_id="org-1",
            scope="publish",
            created_at="2026-07-17T00:00:00Z",
        )
        with AdminTeardropClient("http://test", token="tok.en.sig") as admin:
            with patch.object(
                admin._async,
                "admin_create_client_credentials",
                new=AsyncMock(return_value=result),
            ) as mock:
                req = AdminCreateClientCredentialsRequest(org_id="org-1")
                assert admin.admin_create_client_credentials(req) == result
                mock.assert_awaited_once_with(req)

    def test_admin_create_org(self):
        result = CreateOrgResponse(id="org-1", name="Test", created_at="2026-07-17T00:00:00Z")
        with AdminTeardropClient("http://test", token="tok.en.sig") as admin:
            with patch.object(
                admin._async, "admin_create_org", new=AsyncMock(return_value=result)
            ) as mock:
                req = AdminCreateOrgRequest(name="Test")
                assert admin.admin_create_org(req) == result
                mock.assert_awaited_once_with(req)

    def test_admin_create_user(self):
        result = CreateUserResponse(
            id="u-1",
            email="u@e.com",
            org_id="org-1",
            role="user",
            created_at="2026-07-17T00:00:00Z",
        )
        with AdminTeardropClient("http://test", token="tok.en.sig") as admin:
            with patch.object(
                admin._async, "admin_create_user", new=AsyncMock(return_value=result)
            ) as mock:
                req = AdminCreateUserRequest(email="u@e.com", secret="password123", org_id="org-1")
                assert admin.admin_create_user(req) == result
                mock.assert_awaited_once_with(req)

    # ── MCP ───────────────────────────────────────────────────────────────────

    def test_admin_list_mcp_servers(self):
        result = [
            McpServerResponse(
                id="srv-1",
                org_id="org-1",
                name="my_server",
                url="https://mcp.example.com/sse",
                auth_type="none",
                has_auth=False,
                auth_header_name=None,
                is_active=True,
                timeout_seconds=15,
                created_at="2026-07-17T00:00:00Z",
                updated_at="2026-07-17T00:00:00Z",
            )
        ]
        with AdminTeardropClient("http://test", token="tok.en.sig") as admin:
            with patch.object(
                admin._async, "admin_list_mcp_servers", new=AsyncMock(return_value=result)
            ) as mock:
                assert admin.admin_list_mcp_servers("org-1") == result
                mock.assert_awaited_once_with("org-1")

    # ── Memory ────────────────────────────────────────────────────────────────

    def test_admin_list_org_memories(self):
        result = AdminMemoryListResponse(items=[], total=0)
        with AdminTeardropClient("http://test", token="tok.en.sig") as admin:
            with patch.object(
                admin._async, "admin_list_org_memories", new=AsyncMock(return_value=result)
            ) as mock:
                assert admin.admin_list_org_memories("org-1", limit=25) == result
                mock.assert_awaited_once_with("org-1", limit=25)

    def test_admin_purge_org_memories(self):
        result = AdminMemoryPurgeResponse(status="purged", deleted=5)
        with AdminTeardropClient("http://test", token="tok.en.sig") as admin:
            with patch.object(
                admin._async, "admin_purge_org_memories", new=AsyncMock(return_value=result)
            ) as mock:
                assert admin.admin_purge_org_memories("org-1") == result
                mock.assert_awaited_once_with("org-1")

    # ── Orgs ──────────────────────────────────────────────────────────────────

    def test_admin_get_spending_config(self):
        result = OrgSpendingConfigResponse(
            org_id="org-1",
            balance_usdc=10000,
            spending_limit_usdc=50000,
            is_paused=False,
            daily_spend_usdc=1000,
        )
        with AdminTeardropClient("http://test", token="tok.en.sig") as admin:
            with patch.object(
                admin._async, "admin_get_spending_config", new=AsyncMock(return_value=result)
            ) as mock:
                assert admin.admin_get_spending_config("org-1") == result
                mock.assert_awaited_once_with("org-1")

    def test_admin_update_spending_config(self):
        result = OrgSpendingConfigResponse(
            org_id="org-1",
            balance_usdc=10000,
            spending_limit_usdc=50000,
            is_paused=True,
            daily_spend_usdc=1000,
        )
        with AdminTeardropClient("http://test", token="tok.en.sig") as admin:
            with patch.object(
                admin._async,
                "admin_update_spending_config",
                new=AsyncMock(return_value=result),
            ) as mock:
                req = SpendingConfigUpdate(is_paused=True)
                assert admin.admin_update_spending_config("org-1", req) == result
                mock.assert_awaited_once_with("org-1", req)

    # ── Pricing ───────────────────────────────────────────────────────────────

    def test_admin_upsert_tool_pricing(self):
        result = ToolPricingOverrideResponse(
            tool_name="web_search", cost_usdc=500, description="", updated=True
        )
        with AdminTeardropClient("http://test", token="tok.en.sig") as admin:
            with patch.object(
                admin._async, "admin_upsert_tool_pricing", new=AsyncMock(return_value=result)
            ) as mock:
                req = ToolPricingOverrideRequest(tool_name="web_search", cost_usdc=500)
                assert admin.admin_upsert_tool_pricing(req) == result
                mock.assert_awaited_once_with(req)

    def test_admin_delete_tool_pricing(self):
        result = ToolPricingDeleteResponse(tool_name="web_search", deleted=True)
        with AdminTeardropClient("http://test", token="tok.en.sig") as admin:
            with patch.object(
                admin._async, "admin_delete_tool_pricing", new=AsyncMock(return_value=result)
            ) as mock:
                assert admin.admin_delete_tool_pricing("web_search") == result
                mock.assert_awaited_once_with("web_search")

    # ── Tools ─────────────────────────────────────────────────────────────────

    def test_admin_list_tools(self):
        result = [
            OrgTool(
                id="tool-1",
                org_id="org-1",
                name="my_tool",
                description="Does a thing",
                input_schema={},
                output_schema=None,
                webhook_url="https://e.com/h",
                webhook_method="POST",
                mcp_server_id=None,
                mcp_tool_name=None,
                has_auth=False,
                timeout_seconds=15,
                is_active=True,
                base_price_usdc=0,
                category="",
                tags=[],
                created_at="2026-07-17T00:00:00Z",
                updated_at="2026-07-17T00:00:00Z",
            )
        ]
        with AdminTeardropClient("http://test", token="tok.en.sig") as admin:
            with patch.object(
                admin._async, "admin_list_tools", new=AsyncMock(return_value=result)
            ) as mock:
                assert admin.admin_list_tools("org-1") == result
                mock.assert_awaited_once_with("org-1")

    # ── Usage ─────────────────────────────────────────────────────────────────

    def test_admin_get_usage_org(self):
        result = UsageSummary()
        with AdminTeardropClient("http://test", token="tok.en.sig") as admin:
            with patch.object(
                admin._async, "admin_get_usage_org", new=AsyncMock(return_value=result)
            ) as mock:
                assert admin.admin_get_usage_org("org-1", start="2026-01-01") == result
                mock.assert_awaited_once_with("org-1", start="2026-01-01", end=None)

    def test_admin_get_usage_user(self):
        result = UsageSummary()
        with AdminTeardropClient("http://test", token="tok.en.sig") as admin:
            with patch.object(
                admin._async, "admin_get_usage_user", new=AsyncMock(return_value=result)
            ) as mock:
                assert admin.admin_get_usage_user("user-1") == result
                mock.assert_awaited_once_with("user-1", start=None, end=None)

    # ── Telemetry ─────────────────────────────────────────────────────────────

    def test_admin_get_telemetry_completeness(self):
        result = TelemetryCompletenessResponse(window_days=7, sources=[])
        with AdminTeardropClient("http://test", token="tok.en.sig") as admin:
            with patch.object(
                admin._async,
                "admin_get_telemetry_completeness",
                new=AsyncMock(return_value=result),
            ) as mock:
                assert admin.admin_get_telemetry_completeness(days=30) == result
                mock.assert_awaited_once_with(days=30)

    def test_admin_get_discovery_funnel(self):
        result = DiscoveryFunnelResponse(window_days=7)
        with AdminTeardropClient("http://test", token="tok.en.sig") as admin:
            with patch.object(
                admin._async,
                "admin_get_discovery_funnel",
                new=AsyncMock(return_value=result),
            ) as mock:
                assert admin.admin_get_discovery_funnel(days=30) == result
                mock.assert_awaited_once_with(days=30)

    def test_admin_get_machine_funnel(self):
        result = MachineFunnelResponse(window_days=7)
        with AdminTeardropClient("http://test", token="tok.en.sig") as admin:
            with patch.object(
                admin._async,
                "admin_get_machine_funnel",
                new=AsyncMock(return_value=result),
            ) as mock:
                assert admin.admin_get_machine_funnel(days=30) == result
                mock.assert_awaited_once_with(days=30)
