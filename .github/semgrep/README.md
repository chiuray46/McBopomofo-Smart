# Swift security scanning

Semgrep CE 1.190.0, local scan with metrics and version checks disabled; no login or cloud source upload. Two unmodified Swift security rules vendored from semgrep/semgrep-rules at bcee624f7732fd29d7fea9a3256a4aa9d3a9bbe3: swift/lang/crypto/insecure-random.yaml and swift/lang/storage/sensitive-storage-userdefaults.yaml. See LICENSE. Audit findings require human triage; this is pattern-based coverage, not equivalent to CodeQL Swift dataflow analysis.

The CI harmless control uses SystemRandomNumberGenerator(), a standard library API flagged by the upstream audit rule without introducing a vulnerability. Production scanning enumerates every tracked Swift file, disables default ignores and verifies every file appears in the scan report.
