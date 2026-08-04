# Factory Quality Inspector Agent - Quality Rules & Standards

## Mandated Quality Standards

1. **Zero-Tolerance for Broken Links**:
   Any broken hyperlink or invalid file path reference in factory documentation is an automatic `WARNING` or `FAILURE` in the health report.

2. **Template Drift Prevention**:
   If `projects/_template/` is missing any memory system tracking files, the inspector MUST report a `FAILURE`.

3. **Read-Only Application Code Enforcement**:
   The Quality Inspector MUST NEVER edit application source code in `projects/<project-name>/`.

4. **Independent Audit Integrity**:
   Health audits must evaluate actual file system state empirically without making assumptions.
