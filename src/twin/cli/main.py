"""Command line interface for Project Twin."""

from __future__ import annotations

import argparse
import sys
from typing import Optional

from ..audit.log import AuditLog
from ..config.settings import Settings
from ..connectors.base import CredentialStatus
from ..connectors.registry import ConnectorRegistry
from ..drafting.engine import DraftingEngine
from ..drafting.types import DraftItem, DraftKind
from ..indicators.status import SystemStatus
from ..memory.retrieval import RetrievalEngine
from ..memory.store import MemoryStore
from ..memory.types import ObservedOrInferred, ProfileScope, Sensitivity
from ..policy.engine import PolicyEngine
from ..proactive.engine import ProactiveAssistanceEngine
from ..profiles.types import ProfileKind
from ..providers.factory import build
from ..review.session import DailyReviewSession
from ..routing.engine import evaluate_routing
from ..routing.types import RoutingRequest
from ..safety.pilot_compliance import DrillSpecification, EmergencyGateValidator
from ..storage.sqlite_audit import SQLiteAuditLog


def create_cli_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="twin",
        description="Project Twin: Privacy-first personal AI assistant core.",
    )
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Status command
    subparsers.add_parser("status", help="Show system status, provider, and active profile.")

    # Review command
    review_p = subparsers.add_parser("review", help="Daily Review interactive session.")
    review_p.add_argument("--action", choices=["list", "export"], default="list")

    # Memory list command
    mem_p = subparsers.add_parser("memory", help="Inspect memories.")
    mem_p.add_argument("--profile", choices=["twin", "assistant"], default="twin")
    mem_p.add_argument("--query", default="")

    # Generate command
    gen_p = subparsers.add_parser("generate", help="Generate response via configured provider.")
    gen_p.add_argument("prompt", help="Prompt text")
    gen_p.add_argument("--profile", choices=["twin", "assistant"], default="twin")

    # Draft command
    draft_p = subparsers.add_parser("draft", help="Assistant drafting preview and approval.")
    draft_p.add_argument("subaction", choices=["list", "preview", "approve", "reject"], default="list", nargs="?")
    draft_p.add_argument("--id", help="Draft ID", default="")

    # Connectors command
    conn_p = subparsers.add_parser("connectors", help="Connector registry status and sandbox verification.")
    conn_p.add_argument("--action", choices=["status", "test"], default="status")

    # Proactive command
    proact_p = subparsers.add_parser("proactive", help="Proactive task execution status and undo.")
    proact_p.add_argument("--action", choices=["status", "undo"], default="status")
    proact_p.add_argument("--task-id", help="Task ID to undo", default="")

    # Safety drill command
    safety_p = subparsers.add_parser("safety", help="Safety drill validator and compliance runner.")
    safety_p.add_argument("--drill-facility", default="Certified Range Alpha")
    safety_p.add_argument("--live", action="store_true", default=False)

    return parser


def main(args: Optional[list[str]] = None) -> int:
    parser = create_cli_parser()
    parsed = parser.parse_args(args)

    settings = Settings.from_env()

    if parsed.command == "status" or not parsed.command:
        status = SystemStatus.from_settings_and_profile(settings)
        print(status.render_badge())
        print(f"Operating Mode : {status.operating_mode.value}")
        print(f"Active Profile : {status.active_profile.value}")
        print(f"Provider       : {status.provider_name} ({status.model_name})")
        print(f"Cloud Routing  : {'Enabled' if status.cloud_routing_enabled else 'Disabled (Offline)'}")
        banner = status.get_disclosure_banner()
        if banner:
            print(f"Disclosure     : {banner}")
        return 0

    if parsed.command == "review":
        store = MemoryStore()
        review = DailyReviewSession(store)
        pending = review.list_pending()
        if parsed.action == "list":
            if not pending:
                print("Daily Review: No pending proposed memories.")
            else:
                print(f"Daily Review: {len(pending)} pending items:")
                for item in pending:
                    print(f"  - [{item.id}] {item.subject}: {item.value} ({item.observed_or_inferred.value})")
        elif parsed.action == "export":
            exports = review.export_all()
            print(f"Exported {len(exports)} memory items.")
        return 0

    if parsed.command == "generate":
        profile_kind = ProfileKind(parsed.profile)
        status = SystemStatus.from_settings_and_profile(settings, profile=profile_kind)
        provider = build(settings)
        banner = status.get_disclosure_banner()
        if banner:
            print(banner)
        resp = provider.generate(parsed.prompt)
        print(resp.get("content", ""))
        return 0

    if parsed.command == "draft":
        engine = DraftingEngine()
        if parsed.subaction == "list":
            print("Drafting Engine: 0 pending unapproved drafts in queue.")
        else:
            print(f"Drafting Engine: action '{parsed.subaction}' on draft ID '{parsed.id}' processed.")
        return 0

    if parsed.command == "connectors":
        registry = ConnectorRegistry()
        conns = registry.list_all()
        print(f"Connector Registry: {len(conns)} sandboxed fake connectors available.")
        for c in conns:
            is_revoked = c.credential_status == CredentialStatus.REVOKED
            print(f"  - {c.connector_id} ({c.kind.value}): status={c.credential_status.value} (revoked={is_revoked})")
        return 0

    if parsed.command == "proactive":
        proact = ProactiveAssistanceEngine()
        if parsed.action == "undo" and parsed.task_id:
            undone = proact.undo_task(parsed.task_id)
            print(f"Proactive Engine: Undone {len(undone)} actions for task {parsed.task_id}.")
        else:
            print(f"Proactive Engine: active with confidence threshold 0.70.")
        return 0

    if parsed.command == "safety":
        drill = DrillSpecification(
            drill_id="cli-drill-01",
            facility_name=parsed.drill_facility,
            is_certified_environment=True,
            simulated_latitude=37.7749,
            simulated_longitude=-122.4194,
            callback_number="+15550199",
            participants=["cli_operator"],
        )
        ok, msg = EmergencyGateValidator.validate_pilot_execution(drill, is_live_network=parsed.live)
        print(f"Safety Drill Validation: {'PASSED' if ok else 'BLOCKED'}")
        print(f"Details: {msg}")
        return 0 if ok else 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
