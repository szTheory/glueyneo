#!/usr/bin/env python3
"""Contract regression for the frozen libfuturo provider profile and proposal."""

from __future__ import annotations

from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import private_paths  # noqa: E402

HEADER = ROOT / "include/glueyneo/gn_lf.h"
MIRROR = ROOT / "tests/support/libfuturo_abi_mirror.h"
EXPECTATIONS = ROOT / "tests/support/libfuturo_abi_expectations.h"
PROFILE = ROOT / "docs/libfuturo-profile.md"
PROPOSAL = ROOT / "docs/libfuturo-extension-proposal.md"
HANDOFF = ROOT / "docs/libfuturo-handoff.md"
TESTING = ROOT / "docs/testing.md"
SDK_EXAMPLES = ROOT / "docs/sdk-examples.md"
INTEGRATION = ROOT / "docs/libfuturo-integration.md"
PIN = "3986194fecd41c8e45f7cf0e6d9f2b618898d567"
INCLUDE_DIRECTIVE = re.compile(
    r'^\s*#\s*include\s*[<"]([^>"]+)[>"]', re.MULTILINE
)

STOCK_DECLARATIONS = (
    "gn_lf_get_profile",
    "gn_lf_get_capability",
    "gn_lf_get_snapshot_size",
    "gn_lf_capture_snapshot",
    "gn_lf_restore_snapshot",
    "gn_lf_create",
    "gn_lf_destroy",
    "gn_lf_set_input",
    "gn_lf_load",
    "gn_lf_advance",
    "gn_lf_copy_media",
    "gn_lf_import_media",
)

EXTENSION_VALUES = (
    ("GN_LF_EXTENSION_BIOS_MULTI_SPAN_LOAD", "1"),
    ("GN_LF_EXTENSION_MULTI_REGION_MEDIA", "2"),
    ("GN_LF_EXTENSION_INPUT_PORTS", "3"),
    ("GN_LF_EXTENSION_MVS_CADENCE", "4"),
    ("GN_LF_EXTENSION_XRGB8888", "5"),
    ("GN_LF_EXTENSION_SAVE_TOPOLOGY", "6"),
    ("GN_LF_EXTENSION_ERROR_DETAIL", "7"),
    ("GN_LF_EXTENSION_LIFECYCLE_POLICY", "8"),
)

EXPLICIT_CALLS = (
    "gn_lf_load_multi",
    "gn_lf_save_export_v1",
    "gn_lf_save_import_baseline_v1",
    "gn_lf_save_ack_v1",
    "gn_lf_destroy_checked_v1",
    "gn_lf_unload_checked_v1",
    "gn_lf_extension_query",
)

LF_STATUSES = (
    "LF_OK",
    "LF_INVALID_ARGUMENT",
    "LF_UNSUPPORTED",
    "LF_LIMIT_EXCEEDED",
    "LF_BUFFER_TOO_SMALL",
    "LF_RESOURCE_EXHAUSTED",
)

PROFILE_OPERATIONS = (
    "lf_get_profile",
    "lf_get_capability",
    "lf_get_snapshot_size",
    "lf_capture_snapshot",
    "lf_restore_snapshot",
    "lf_create",
    "lf_destroy",
    "lf_set_input",
    "lf_load",
    "lf_advance",
    "lf_copy_media",
    "lf_import_media",
)

PROPOSAL_SYMBOLS = (
    "lf_region_role",
    "lf_load_span",
    "lf_load_request_v2",
    "lf_load_v2",
    "lf_input_port_id",
    "lf_input_port_state",
    "lf_input_v2",
    "LF_TIME_MVS_MASTER_TICK",
    "LF_VIDEO_XRGB8888",
    "lf_save_mode",
    "lf_snapshot_info",
    "lf_save_scope",
    "lf_save_receipt",
    "lf_save_export",
    "lf_save_import",
    "lf_save_ack",
    "lf_save_scope_renew",
    "lf_get_snapshot_info",
    "lf_error_detail",
    "lf_get_error_detail",
    "lf_lifecycle_policy",
    "lf_lifecycle_result",
    "lf_destroy_v2",
    "lf_unload_v2",
)

GAP_LABELS = (
    "BIOS and multi-span load",
    "Multi-region media",
    "Input ports",
    "MVS 12 MHz cadence",
    "XRGB8888 video",
    "Save topology",
    "Error detail",
    "Lifecycle policy",
)

FORBIDDEN_URL_FORMS = ("http://", "https://", "git@", "ssh://", "git://")
GN_LF_API_DECLARATION = re.compile(
    r"^\s*GN_LF_API\s+lf_status\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(",
    re.MULTILINE,
)


def includes(text: str) -> set[str]:
    return set(INCLUDE_DIRECTIVE.findall(text))


class LibfuturoContractTests(unittest.TestCase):
    def setUp(self) -> None:
        self.header = HEADER.read_text(encoding="utf-8")
        self.mirror = MIRROR.read_text(encoding="utf-8")
        self.expectations = EXPECTATIONS.read_text(encoding="utf-8")
        self.profile = PROFILE.read_text(encoding="utf-8")
        self.proposal = PROPOSAL.read_text(encoding="utf-8")
        self.handoff = HANDOFF.read_text(encoding="utf-8")
        self.testing = TESTING.read_text(encoding="utf-8")
        self.sdk_examples = SDK_EXAMPLES.read_text(encoding="utf-8")
        self.integration = INTEGRATION.read_text(encoding="utf-8")

    def test_header_declares_provider_abi_version(self) -> None:
        self.assertIn("GN_LF_ABI_VERSION", self.header)
        self.assertIn("GN_LF_ABI_VERSION UINT32_C(1)", self.header)

    def test_header_declares_every_extension_value(self) -> None:
        for name, value in EXTENSION_VALUES:
            with self.subTest(name=name):
                pattern = re.compile(rf"\b{name}\s*=\s*{value}\b")
                self.assertRegex(self.header, pattern)

    def test_header_declares_every_stock_mapping(self) -> None:
        for name in STOCK_DECLARATIONS:
            with self.subTest(name=name):
                self.assertIn(name, self.header)

    def test_header_declares_every_explicit_extension_call(self) -> None:
        for name in EXPLICIT_CALLS:
            with self.subTest(name=name):
                self.assertIn(name, self.header)

    def test_header_exports_no_bare_lf_function(self) -> None:
        declared = GN_LF_API_DECLARATION.findall(self.header)
        self.assertEqual(len(declared), 19)
        for name in declared:
            with self.subTest(name=name):
                self.assertTrue(
                    name.startswith("gn_lf_"),
                    f"{name} is exported without the gn_lf_ namespace",
                )

    def test_header_includes_only_standard_headers(self) -> None:
        self.assertEqual(includes(self.header), {"stddef.h", "stdint.h"})

    def test_header_does_not_include_mirror_native_or_pin_header(self) -> None:
        included = includes(self.header)
        for forbidden in (
            "glueyneo.h",
            "glueyneo/glueyneo.h",
            "libfuturo_abi_mirror.h",
            "libfuturo.h",
            "libfuturo/libfuturo.h",
        ):
            with self.subTest(include=forbidden):
                self.assertNotIn(forbidden, included)

    def test_mirror_and_expectations_include_only_standard_headers(self) -> None:
        for name, text in (
            ("mirror", self.mirror),
            ("expectations", self.expectations),
        ):
            with self.subTest(artifact=name):
                self.assertEqual(includes(text), {"stddef.h", "stdint.h"})

    def test_mirror_and_expectations_do_not_include_provider_or_pin_header(
        self,
    ) -> None:
        for name, text in (
            ("mirror", self.mirror),
            ("expectations", self.expectations),
        ):
            included = includes(text)
            for forbidden in (
                "glueyneo/gn_lf.h",
                "libfuturo.h",
                "libfuturo/libfuturo.h",
            ):
                with self.subTest(artifact=name, include=forbidden):
                    self.assertNotIn(forbidden, included)

    def test_profile_names_effective_configuration(self) -> None:
        self.assertIn("glueyneo-mvs-v1", self.profile)
        self.assertIn("glueyneo-mvs-v1-rgb24", self.profile)
        self.assertIn("effective_configuration_id", self.profile)

    def test_profile_records_frozen_values(self) -> None:
        for value in ("15625/264", "0x000FFFFF", "1624", "65632", "73400320"):
            with self.subTest(value=value):
                self.assertIn(value, self.profile)
        self.assertIn("812", self.profile)
        self.assertIn("2 channels", self.profile.lower())
        self.assertIn("UINT32_MAX", self.profile)
        self.assertNotIn("| max_guest_units | 1 |", self.profile)

    def test_profile_names_all_six_statuses(self) -> None:
        for status in LF_STATUSES:
            with self.subTest(status=status):
                self.assertIn(status, self.profile)

    def test_profile_names_all_twelve_operations(self) -> None:
        for operation in PROFILE_OPERATIONS:
            with self.subTest(operation=operation):
                self.assertIn(operation, self.profile)

    def test_profile_names_native_reason_families(self) -> None:
        self.assertIn("GN_STATE_REASON_INVALID_STATE", self.profile)
        self.assertIn("GN_STATE_REASON_GUEST_FAULT", self.profile)
        self.assertIn("GN_STATE_REASON_CAPACITY", self.profile)
        self.assertIn("GN_STATE_REASON_MEDIA_IDENTITY", self.profile)
        self.assertIn("GN_MVS_SAVE_REASON_HOST_WORK_PENDING", self.profile)
        self.assertIn("GN_MVS_SAVE_REASON_STALE_RECEIPT", self.profile)
        self.assertIn("GN_MVS_SAVE_REASON_RECEIPT_CONSUMED", self.profile)
        self.assertIn("GN_MVS_SAVE_REASON_STARTUP_CLOSED", self.profile)
        self.assertIn("GN_MVS_SAVE_REASON_CAPACITY", self.profile)

    def test_profile_records_save_topology(self) -> None:
        for term in ("GNST", "GNSV", "historical", "preserve-current", "receipt", "ack", "dirty"):
            with self.subTest(term=term):
                self.assertIn(term.lower(), self.profile.lower())

    def test_profile_records_restore_v2_as_implemented(self) -> None:
        self.assertIn("gn_state_restore_v2", self.profile)
        self.assertIn("GN_STATE_RESTORE_HISTORICAL_SRAM", self.profile)
        self.assertIn("GN_STATE_RESTORE_PRESERVE_CURRENT_SRAM", self.profile)
        self.assertNotIn("Phase 19 target", self.profile)
        self.assertNotIn("does not exist in the current native header", self.profile)
        self.assertIn("gn_state_restore_v1", self.profile)
        self.assertIn("never patched", self.profile)

    def test_profile_records_stock_media_copy_and_generation(self) -> None:
        """Phase 19 implements the stock copy/import mappings and their rules.

        The identity, the payload-change generation rule and the
        non-interleaving rule are host-visible contracts, so the profile must
        state them together with the implemented status.
        """
        self.assertIn("Phase 19 implements", self.profile)
        self.assertIn(
            "All twelve stock mappings are functional", self.profile
        )
        self.assertNotIn("remain unimplemented", self.profile)
        self.assertIn("glueyneo-mvs-sram-v1", self.profile)
        self.assertIn("guest_generation", self.profile)
        self.assertIn("payload-change counter", self.profile)
        self.assertIn("first observation after load", self.profile)
        self.assertIn("saturates at", self.profile)
        self.assertIn("must not interleave", self.profile)
        self.assertIn("GN_MVS_SAVE_REASON_STALE_RECEIPT", self.profile)
        # The v1 native contract stays unchanged and GNST bytes are never
        # patched to emulate a provider behavior.
        self.assertIn("gn_state_restore_v1", self.profile)
        self.assertIn("never patched", self.profile)

    def test_profile_records_include_order(self) -> None:
        lowered = self.profile.lower()
        self.assertIn("include `libfuturo.h` first", lowered)
        self.assertIn("then `gn_lf.h`", lowered)
        self.assertIn("reverse order is unsupported", lowered)

    def test_proposal_names_every_symbol(self) -> None:
        for symbol in PROPOSAL_SYMBOLS:
            with self.subTest(symbol=symbol):
                self.assertIn(symbol, self.proposal)

    def test_proposal_names_every_gap(self) -> None:
        for label in GAP_LABELS:
            with self.subTest(label=label):
                self.assertIn(label, self.proposal)

    def test_proposal_pins_the_same_revision(self) -> None:
        self.assertIn(PIN, self.proposal)
        self.assertIn("include/libfuturo/libfuturo.h", self.proposal)

    def test_documents_state_their_non_claims(self) -> None:
        for name, text in (("profile", self.profile), ("proposal", self.proposal)):
            with self.subTest(document=name):
                self.assertIn("does not claim", text)
                self.assertIn("adapter", text)

    def test_handoff_and_testing_link_both_documents(self) -> None:
        for text in (self.handoff, self.testing):
            self.assertIn("libfuturo-profile.md", text)
            self.assertIn("libfuturo-extension-proposal.md", text)

    def test_integration_guide_covers_installed_adoption(self) -> None:
        for value in (
            "Glueyneo::libfuturo",
            "GN_LF_ABI_VERSION",
            "SOVERSION",
            "glueyneo-mvs-v1",
            "glueyneo-mvs-v1-rgb24",
            "tests/libfuturo/glueyneo-contract.diff",
            "tests/consumers/libfuturo_consumer.c",
            "libfuturo.h` first",
            "then `gn_lf.h`",
        ):
            with self.subTest(value=value):
                self.assertIn(value, self.integration)
        # The diff lives in the Glueyneo source tree and applies to the pinned
        # libfuturo checkout, so the guide must name the `git -C` form and the
        # source-archive origin rather than a command that cannot run from
        # either tree.
        self.assertIn(PIN, self.integration)
        self.assertIn("git -C", self.integration)
        self.assertIn("Glueyneo source archive", self.integration)
        self.assertIn("not in the installed SDK archive", self.integration)
        self.assertNotIn(
            "\ngit apply tests/libfuturo/glueyneo-contract.diff", self.integration
        )
        self.assertIn("does not claim that libfuturo supports Glueyneo", self.integration)

    def test_integration_guide_names_the_unqualified_remainder(self) -> None:
        lowered = self.integration.lower()
        for token in (
            "registration",
            "paired",
            "broad",
            "hardware",
            "performance",
            "concurrency",
            "durability",
            "portability",
        ):
            with self.subTest(token=token):
                self.assertIn(token, lowered)

    def test_integration_guide_links_the_sibling_documents(self) -> None:
        for link in (
            "libfuturo-profile.md",
            "libfuturo-handoff.md",
            "libfuturo-extension-proposal.md",
        ):
            with self.subTest(link=link):
                self.assertIn(link, self.integration)

    def test_handoff_and_testing_point_to_the_integration_guide(self) -> None:
        for name, text in (("handoff", self.handoff), ("testing", self.testing)):
            with self.subTest(document=name):
                self.assertIn("libfuturo-integration.md", text)

    def test_profile_states_the_claims_matrix(self) -> None:
        self.assertIn("## 5. Claims matrix", self.profile)
        section = self.profile.split("## 5. Claims matrix", 1)[1].split(
            "## 6. Out of scope", 1)[0]
        rows = dict(re.findall(
            r"(?m)^\| ([^|]+?) \| "
            r"(Supported|Tested|Unimplemented|Unqualified) \|",
            section,
        ))
        # Bind every capability to its status so a swapped status fails even
        # when all four status tokens remain present elsewhere.
        self.assertEqual(rows, {
            "Provider library and `gn_lf_*` surface": "Supported",
            "Installed relocated consumers": "Tested",
            "The twelve stock `lf_*` mappings": "Supported",
            "libfuturo registration and paired play": "Unimplemented",
            "Broad commercial titles": "Unqualified",
            "Hardware fidelity": "Unqualified",
            "Performance": "Unqualified",
            "Concurrency / multi-thread use": "Unqualified",
            "Stable snapshot format, crash durability and cross-build portability":
                "Unqualified",
        })
        self.assertIn(
            "This matrix does not claim that libfuturo supports Glueyneo.",
            section,
        )

    def test_documents_do_not_make_a_positive_support_claim(self) -> None:
        negation = "does not claim that libfuturo supports Glueyneo"
        positive = re.compile(
            r"(?i)libfuturo\s+(?:now\s+)?supports\s+Glueyneo"
            r"|Glueyneo\s+is\s+supported\s+by\s+libfuturo"
        )
        for name, text, requires_negation in (
            ("integration", self.integration, True),
            ("profile", self.profile, True),
            ("handoff", self.handoff, True),
            ("testing", self.testing, False),
            ("sdk-examples", self.sdk_examples, False),
        ):
            with self.subTest(document=name):
                if requires_negation:
                    self.assertIn(negation, text)
                residual = text.replace(negation, "")
                self.assertIsNone(positive.search(residual), name)

    def test_documents_have_no_private_repository_url(self) -> None:
        for name, text in (
            ("header", self.header),
            ("profile", self.profile),
            ("proposal", self.proposal),
            ("integration", self.integration),
        ):
            for form in FORBIDDEN_URL_FORMS:
                with self.subTest(document=name, form=form):
                    self.assertNotIn(form, text)

    def test_documents_have_no_private_paths(self) -> None:
        for name, text in (
            ("header", self.header),
            ("profile", self.profile),
            ("proposal", self.proposal),
            ("integration", self.integration),
        ):
            with self.subTest(document=name):
                private_paths.scan_public(text, (ROOT,))
        with self.assertRaises(private_paths.PrivatePathError):
            private_paths.scan_public("owner path " + str(ROOT) + "/private.zip",
                                      (ROOT,))

    def test_documents_agree_on_the_import_media_provider_mapping(self) -> None:
        """Stock `lf_import_media` maps to `gn_lf_import_media` everywhere.

        The save-topology baseline import is a separate call,
        `gn_lf_save_import_baseline_v1`, and is not the provider call for the
        stock `lf_import_media` route. The proposal's mapping table, its Gap 6
        paragraph and the profile must state the same assignment so a future
        edit cannot reintroduce the split.
        """
        proposal = re.sub(r"\s+", " ", self.proposal)
        profile = re.sub(r"\s+", " ", self.profile)

        table_row = next(
            (
                line
                for line in self.proposal.splitlines()
                if line.startswith("| `lf_import_media` |")
            ),
            None,
        )
        self.assertIsNotNone(
            table_row, "proposal mapping table has no lf_import_media row"
        )
        self.assertIn("`gn_lf_import_media`", table_row)
        self.assertIn("`gn_lf_save_import_baseline_v1`", table_row)

        self.assertIn(
            "The stock `lf_import_media` call maps to `gn_lf_import_media`.",
            proposal,
        )
        self.assertIn(
            "The save-topology baseline import maps to "
            "`gn_lf_save_import_baseline_v1`",
            proposal,
        )
        self.assertNotIn(
            "The baseline save import is the stock `lf_import_media` route",
            proposal,
        )

        self.assertIn(
            "`lf_import_media` has the stock provider call "
            "`gn_lf_import_media`",
            profile,
        )
        self.assertIn("save-topology `gn_lf_save_import_baseline_v1`", profile)
        self.assertNotIn(
            "stock `gn_lf_restore_snapshot` and "
            "`gn_lf_save_import_baseline_v1`",
            profile,
        )


if __name__ == "__main__":
    unittest.main()
