import sys
import asyncio
import unittest
import tempfile
import shutil
from pathlib import Path

# Add workspace root and factory-runtime to path
workspace_dir = Path(__file__).resolve().parent.parent
runtime_dir = workspace_dir / "factory-runtime"

if str(runtime_dir) not in sys.path:
    sys.path.insert(0, str(runtime_dir))
if str(workspace_dir) not in sys.path:
    sys.path.insert(0, str(workspace_dir))

from events.event_bus import (
    EventBus,
    AgentJoinedTeam,
    MessageSent,
    NegotiationStarted,
    ConsensusReached,
    ConflictDetected,
    ConflictResolved,
    ReviewCompleted
)

from collaboration.agent_message import AgentMessage, MessageType, MessagePriority
from collaboration.message_bus import AgentMessageBus
from collaboration.conversation_manager import ConversationManager
from collaboration.role_manager import RoleManager, AgentRole
from collaboration.team_manager import TeamManager
from collaboration.agent_presence import AgentPresence, PresenceState
from collaboration.heartbeat_manager import HeartbeatManager
from collaboration.protocol_manager import ProtocolManager
from collaboration.task_delegator import TaskDelegator
from collaboration.agent_negotiator import AgentNegotiator
from collaboration.voting_engine import VotingEngine, VotingStrategy
from collaboration.consensus_engine import ConsensusEngine
from collaboration.conflict_resolver import ConflictResolver
from collaboration.review_engine import ReviewEngine
from collaboration.collaboration_memory import CollaborationMemory
from collaboration.agent_coordinator import AgentCoordinator, CoordinationStep
from collaboration.collaboration_engine import CollaborationEngine

class TestCollaboration(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.temp_workspace = Path(self.temp_dir)

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_agent_message_creation(self):
        msg = AgentMessage(
            sender="backend-agent",
            receiver="database-agent",
            message_type=MessageType.REQUEST,
            payload={"query": "SELECT * FROM users"}
        )
        self.assertEqual(msg.sender, "backend-agent")
        self.assertEqual(msg.receiver, "database-agent")
        self.assertTrue(msg.id.startswith("msg_"))

    def test_message_bus_send_and_subscribe(self):
        bus = AgentMessageBus()
        received = []

        def handler(msg):
            received.append(msg)

        bus.subscribe("database-agent", handler)

        msg = AgentMessage(sender="backend-agent", receiver="database-agent", payload={"data": 123})
        delivered = bus.send(msg)

        self.assertTrue(delivered)
        self.assertEqual(len(received), 1)
        self.assertEqual(received[0].payload["data"], 123)

    def test_message_bus_broadcast(self):
        bus = AgentMessageBus()
        rec_a = []
        rec_b = []

        bus.subscribe("agent_a", lambda m: rec_a.append(m))
        bus.subscribe("agent_b", lambda m: rec_b.append(m))

        msg = AgentMessage(sender="architect-agent", payload={"notice": "sync"})
        count = bus.broadcast(msg)

        self.assertEqual(count, 2)
        self.assertEqual(len(rec_a), 1)
        self.assertEqual(len(rec_b), 1)

    def test_message_bus_queue_pending(self):
        bus = AgentMessageBus()
        msg = AgentMessage(sender="a", receiver="offline_agent")
        delivered = bus.send(msg)

        self.assertFalse(delivered)
        pending = bus.pop_queue("offline_agent")
        self.assertEqual(len(pending), 1)

    def test_message_bus_dead_letter_and_retry(self):
        bus = AgentMessageBus()

        def faulty_handler(m):
            raise RuntimeError("Crash")

        bus.subscribe("agent_err", faulty_handler)
        msg = AgentMessage(sender="a", receiver="agent_err")
        bus.send(msg)

        dl = bus.dead_letter()
        self.assertEqual(len(dl), 1)

    def test_conversation_manager_threads(self):
        cm = ConversationManager()
        msg1 = AgentMessage(sender="a", receiver="b", conversation_id="conv_1", payload={"txt": "hi"})
        cm.add_message(msg1)

        thread = cm.get_thread("conv_1")
        self.assertIsNotNone(thread)
        self.assertEqual(len(thread.messages), 1)
        self.assertIn("a", thread.participants)

    def test_role_manager_assignment(self):
        rm = RoleManager()
        rm.assign_role("arch_agent", AgentRole.ARCHITECT)
        roles = rm.get_roles("arch_agent")
        self.assertIn(AgentRole.ARCHITECT, roles)

    def test_role_manager_authority(self):
        rm = RoleManager()
        rm.assign_role("arch_agent", AgentRole.ARCHITECT)
        rm.assign_role("dev_agent", AgentRole.IMPLEMENTER)

        self.assertEqual(rm.get_max_authority("arch_agent"), 100)
        self.assertEqual(rm.get_max_authority("dev_agent"), 50)

    def test_role_manager_capabilities(self):
        rm = RoleManager()
        rm.assign_role("sec_agent", AgentRole.SECURITY_AUDITOR)
        self.assertTrue(rm.has_capability("sec_agent", "security_veto"))

    def test_team_manager_create_and_destroy(self):
        tm = TeamManager()
        team = tm.create_team("t1", "Alpha Team")
        self.assertEqual(team.name, "Alpha Team")

        destroyed = tm.destroy_team("t1")
        self.assertTrue(destroyed)

    def test_team_manager_add_and_remove_agent(self):
        tm = TeamManager()
        tm.create_team("t1", "Alpha")
        tm.add_agent("t1", "a1", [AgentRole.IMPLEMENTER])

        team = tm.get_team("t1")
        self.assertIn("a1", team.members)

        tm.remove_agent("t1", "a1")
        self.assertNotIn("a1", team.members)

    def test_team_manager_preconfigured_software_team(self):
        tm = TeamManager()
        team = tm.create_software_engineering_team("software_team")

        self.assertEqual(len(team.members), 6)
        self.assertIn("architect-agent", team.members)
        self.assertIn("qa-agent", team.members)

    def test_agent_presence_tracking(self):
        presence = AgentPresence()
        presence.update_presence("agent1", PresenceState.ONLINE, current_task="Coding")

        rec = presence.get_presence("agent1")
        self.assertEqual(rec.state, PresenceState.ONLINE)
        self.assertEqual(rec.current_task, "Coding")

    def test_heartbeat_manager_ping_pong(self):
        hm = HeartbeatManager()
        hm.record_ping("a1")
        hm.record_pong("a1")

        state = hm.check_health("a1")
        self.assertEqual(state, PresenceState.ONLINE)

    def test_heartbeat_manager_timeout(self):
        hm = HeartbeatManager(timeout_seconds=0.01)
        hm.record_ping("a1")
        asyncio.run(asyncio.sleep(0.02))

        state = hm.check_health("a1")
        self.assertEqual(state, PresenceState.FAILED)

    def test_protocol_manager_validation(self):
        pm = ProtocolManager()
        m1 = AgentMessage(sender="a", receiver="b", message_type=MessageType.REQUEST)
        self.assertTrue(pm.validate_message(m1))

        m2 = AgentMessage(sender="b", receiver="a", message_type=MessageType.RESPONSE)
        self.assertTrue(pm.validate_message(m2, previous_message=m1))

    def test_task_delegator_split_and_assign(self):
        tm = TeamManager()
        tm.create_software_engineering_team("team_dev")

        td = TaskDelegator(team_manager=tm)
        subtasks = td.delegate_task("p_task_1", "team_dev", "Build User Auth Feature")

        self.assertEqual(len(subtasks), 4)
        self.assertEqual(subtasks[0].parent_task_id, "p_task_1")

    def test_agent_negotiator_proposal_and_challenge(self):
        neg = AgentNegotiator()
        prop = neg.propose_solution("backend", "database_choice", {"db": "PostgreSQL"})

        self.assertEqual(prop.status, "OPEN")

        challenged = neg.challenge_decision("database-agent", prop.proposal_id, "Policy requires SQL Server", {"db": "SQL Server"})
        self.assertTrue(challenged)
        self.assertEqual(prop.status, "CHALLENGED")

    def test_voting_engine_majority_vote(self):
        ve = VotingEngine()
        votes = {"a1": "Postgres", "a2": "Postgres", "a3": "MySQL"}
        res = ve.tally_votes(votes, strategy=VotingStrategy.MAJORITY_VOTE)

        self.assertEqual(res.winning_option, "Postgres")
        self.assertAlmostEqual(res.confidence, 0.67, delta=0.05)

    def test_voting_engine_weighted_vote(self):
        rm = RoleManager()
        rm.assign_role("arch", AgentRole.ARCHITECT)  # authority 100
        rm.assign_role("dev1", AgentRole.IMPLEMENTER)  # authority 50
        rm.assign_role("dev2", AgentRole.IMPLEMENTER)  # authority 50

        ve = VotingEngine(role_manager=rm)
        votes = {"arch": "Architecture A", "dev1": "Architecture B", "dev2": "Architecture B"}
        res = ve.tally_votes(votes, strategy=VotingStrategy.WEIGHTED_VOTE)

        # 100 vs (50+50) = 100 vs 100 tie or first choice winner
        self.assertTrue(res.winning_option in ["Architecture A", "Architecture B"])

    def test_voting_engine_architect_override(self):
        ve = VotingEngine()
        votes = {"dev1": "Choice B", "dev2": "Choice B", "arch": "Choice A"}
        res = ve.tally_votes(votes, strategy=VotingStrategy.ARCHITECT_OVERRIDE, architect_agent_id="arch")

        self.assertEqual(res.winning_option, "Choice A")

    def test_consensus_engine_decision(self):
        ce = ConsensusEngine()
        votes = {"a1": "A", "a2": "A", "a3": "B"}
        dec = ce.reach_consensus("d1", "API Protocol", votes)

        self.assertEqual(dec.winning_option, "A")
        self.assertEqual(dec.decision_id, "d1")

    def test_conflict_resolver_architecture_conflict(self):
        rm = RoleManager()
        rm.assign_role("arch", AgentRole.ARCHITECT)

        cr = ConflictResolver(role_manager=rm)
        proposals = {
            "dev": {"arch": "Monolith"},
            "arch": {"arch": "Microservices"}
        }

        res = cr.resolve_conflict("architecture", proposals)
        self.assertEqual(res.resolved_by, "arch")
        self.assertEqual(res.strategy_used, "ARCHITECTURE_AUTHORITY")

    def test_conflict_resolver_security_authority(self):
        rm = RoleManager()
        rm.assign_role("sec", AgentRole.SECURITY_AUDITOR)

        cr = ConflictResolver(role_manager=rm)
        proposals = {
            "dev": {"auth": "Basic Auth"},
            "sec": {"auth": "OAuth2 JWT"}
        }

        res = cr.resolve_conflict("code", proposals)
        self.assertEqual(res.resolved_by, "sec")
        self.assertEqual(res.strategy_used, "SECURITY_AUTHORITY")

    def test_conflict_resolver_priority_rules(self):
        rm = RoleManager()
        rm.assign_role("lead", AgentRole.PLANNER)  # authority 75
        rm.assign_role("dev", AgentRole.IMPLEMENTER)  # authority 50

        cr = ConflictResolver(role_manager=rm)
        proposals = {
            "dev": {"style": "tabs"},
            "lead": {"style": "spaces"}
        }

        res = cr.resolve_conflict("general", proposals)
        self.assertEqual(res.resolved_by, "lead")
        self.assertEqual(res.strategy_used, "PRIORITY_RULES")

    def test_review_engine_peer_review_workflow(self):
        re_engine = ReviewEngine()
        ticket = re_engine.submit_for_review("auth_controller.py", "backend", {"code": "def login(): pass"})

        self.assertEqual(ticket.status, "PENDING_REVIEW")

        updated = re_engine.add_review(ticket.ticket_id, "qa", approved=True, comments="Tests pass", review_type="qa")
        self.assertEqual(updated.status, "QA_APPROVED")

        updated_sec = re_engine.add_review(ticket.ticket_id, "sec", approved=True, comments="No injection", review_type="security")
        self.assertEqual(updated_sec.status, "SECURITY_APPROVED")

    def test_review_engine_approval_and_rejection(self):
        re_engine = ReviewEngine()
        ticket = re_engine.submit_for_review("user_model.py", "backend", {"code": "class User: pass"})

        updated = re_engine.add_review(ticket.ticket_id, "qa", approved=False, comments="Missing validation", review_type="qa")
        self.assertEqual(updated.status, "REJECTED")

    def test_collaboration_memory_integration(self):
        cm = CollaborationMemory()

        async def run():
            return await cm.record_collaboration_event("dec_1", "decision", "Selected Postgres DB", ["architect", "database"])

        rec = asyncio.run(run())
        self.assertEqual(rec.record_id, "dec_1")
        self.assertEqual(len(cm.get_history()), 1)

    def test_agent_coordinator_sequential(self):
        ac = AgentCoordinator()
        steps = [
            CoordinationStep("s1", "architect", "design"),
            CoordinationStep("s2", "backend", "implement")
        ]

        async def dummy_exec(step):
            return f"Done {step.action}"

        async def run():
            return await ac.run_sequential_pipeline(steps, dummy_exec)

        res = asyncio.run(run())
        self.assertEqual(len(res), 2)
        self.assertEqual(res[0]["result"], "Done design")

    def test_agent_coordinator_parallel(self):
        ac = AgentCoordinator()
        steps = [
            CoordinationStep("s1", "backend", "build_api"),
            CoordinationStep("s2", "frontend", "build_ui")
        ]

        async def dummy_exec(step):
            return f"Parallel {step.action}"

        async def run():
            return await ac.run_parallel_pipeline(steps, dummy_exec)

        res = asyncio.run(run())
        self.assertEqual(len(res), 2)

    def test_collaboration_engine_facade(self):
        ce = CollaborationEngine(workspace_root=self.temp_workspace)
        team = ce.create_team("t_facade", "Facade Team")
        self.assertEqual(team.team_id, "t_facade")

        msg = AgentMessage(sender="a1", receiver="a2", payload={"txt": "hello"})
        sent = ce.send_agent_message(msg)
        self.assertFalse(sent)  # Queued because receiver offline

    def test_event_bus_collaboration_notifications(self):
        bus = EventBus()
        events = []

        def handler(evt):
            events.append(evt)

        bus.subscribe(AgentJoinedTeam, handler)

        ce = CollaborationEngine(event_bus=bus, workspace_root=self.temp_workspace)
        ce.create_team("t1", "Team 1")
        ce.add_agent_to_team("t1", "agent1", [AgentRole.IMPLEMENTER])

        self.assertEqual(len(events), 1)

    def test_full_collaboration_team_workflow(self):
        ce = CollaborationEngine(workspace_root=self.temp_workspace)

        # 1. Create software engineering team
        team = ce.team_manager.create_software_engineering_team("prod_team")

        # 2. Delegate task
        subtasks = ce.delegate_team_task("task_001", "prod_team", "User Management API")
        self.assertEqual(len(subtasks), 4)

        # 3. Propose and negotiate
        prop = ce.propose_solution("backend-agent", "auth_db", {"db": "PostgreSQL"})
        ce.negotiator.challenge_decision("database-agent", prop.proposal_id, "Policy requirement", {"db": "SQL Server"})

        # 4. Resolve conflict
        res = ce.resolve_team_conflict("architecture", {
            "backend-agent": {"db": "PostgreSQL"},
            "architect-agent": {"db": "SQL Server"}
        })
        self.assertEqual(res.resolved_by, "architect-agent")

        # 5. Peer review code
        ticket = ce.submit_and_review_artifact("auth_service.py", "backend-agent", {"code": "v1"}, "qa-agent", True, "Pass", "qa")
        self.assertEqual(ticket.status, "QA_APPROVED")

    def test_backward_compatibility(self):
        ce = CollaborationEngine(workspace_root=self.temp_workspace)
        ce.ping_agent_heartbeat("backend-agent")
        self.assertEqual(ce.presence.get_presence("backend-agent").state, PresenceState.ONLINE)

    def test_presence_state_updates(self):
        presence = AgentPresence()
        presence.update_presence("a1", PresenceState.BUSY, current_task="Testing")
        self.assertIn("a1", presence.list_online_agents())

if __name__ == "__main__":
    unittest.main()
