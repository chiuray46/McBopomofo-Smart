# Local Swift security audits

SwiftLint 0.65.1 (MIT), official portable release pinned by SHA-256 in workflow. Two focused repository-owned regex audit rules cover random API use and sensitive UserDefaults storage, the same audit areas as the previous scanner. This is limited pattern-based security auditing, not whole-program dataflow analysis. Findings require human review; strict mode fails on every finding. No remote rules, login, telemetry service or source upload to a scanner vendor.

Every tracked Swift file is passed explicitly with cache disabled; reported processed count must match. Xcode 27 swiftc -frontend -parse independently validates complete macro-aware source syntax without executing or expanding macros. A harmless standard-library random-generator control inside #expect verifies parser and detection. SwiftLint emits native SARIF under a distinct category.

Official references: https://github.com/realm/SwiftLint/releases/tag/0.65.1 and https://github.com/realm/SwiftLint/blob/0.65.1/README.md#defining-custom-rules .
