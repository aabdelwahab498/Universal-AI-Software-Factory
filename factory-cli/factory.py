import sys
import argparse
from pathlib import Path

# Add factory-cli package directory to path if needed for execution
cli_dir = Path(__file__).resolve().parent
workspace_dir = cli_dir.parent

if str(cli_dir) not in sys.path:
    sys.path.insert(0, str(cli_dir))
if str(workspace_dir) not in sys.path:
    sys.path.insert(0, str(workspace_dir))

from engine.command_runner import CommandRunner
from commands.status import execute_status
from commands.onboard import execute_onboard
from commands.analyze import execute_analyze
from commands.create_feature import execute_create_feature
from commands.security import execute_security
from commands.release import execute_release
from commands.generate_app import execute_generate_app
from commands.generate import (
    execute_generate,
    execute_validate,
    execute_package,
    execute_inspect,
)

def main():
    parser = argparse.ArgumentParser(
        prog="factory",
        description="Universal AI Software Factory CLI v0.19.1"
    )

    subparsers = parser.add_subparsers(dest="command", help="Available subcommands")

    # factory status
    subparsers.add_parser("status", help="Display factory version, projects, agents and health status")

    # factory onboard <project-name>
    onboard_parser = subparsers.add_parser("onboard", help="Onboard a new project and initialize memory files")
    onboard_parser.add_argument("project_name", help="Name of the project to onboard")

    # factory analyze <project-path>
    analyze_parser = subparsers.add_parser("analyze", help="Analyze codebase structure and stack")
    analyze_parser.add_argument("project_path", help="Path to project directory")

    # factory create-feature <feature-name>
    feature_parser = subparsers.add_parser("create-feature", help="Generate feature execution plan")
    feature_parser.add_argument("feature_name", help="Name of feature to create")
    feature_parser.add_argument("--project", "-p", help="Target project name", default=None)

    # factory security
    sec_parser = subparsers.add_parser("security", help="Execute security audit workflow")
    sec_parser.add_argument("--project", "-p", help="Target project name", default=None)

    # factory release
    rel_parser = subparsers.add_parser("release", help="Execute release process workflow")
    rel_parser.add_argument("--project", "-p", help="Target project name", default=None)

    # factory generate [prompt] [--prompt-file <file>] [--out <dir>] [--name <name>]
    gen_brief_parser = subparsers.add_parser("generate", help="Generate full-stack application from natural language prompt brief")
    gen_brief_parser.add_argument("prompt", nargs="?", help="Natural language brief describing the application", default=None)
    gen_brief_parser.add_argument("--prompt-file", "-f", help="Path to text file containing prompt brief", default=None)
    gen_brief_parser.add_argument("--out", "-o", help="Output directory for generated project", default=None)
    gen_brief_parser.add_argument("--name", "-n", help="Optional project name", default=None)

    # factory validate <spec_path>
    val_parser = subparsers.add_parser("validate", help="Validate project specification JSON schema")
    val_parser.add_argument("spec_path", help="Path to project specification JSON file")

    # factory package <project_path>
    pkg_parser = subparsers.add_parser("package", help="Statically verify project packaging manifests")
    pkg_parser.add_argument("project_path", help="Path to generated project directory")

    # factory inspect <project_path>
    insp_parser = subparsers.add_parser("inspect", help="Inspect generated project structure and manifest.json")
    insp_parser.add_argument("project_path", help="Path to generated project directory")

    # factory generate-app <spec_path> [--out <dir>]
    gen_app_parser = subparsers.add_parser("generate-app", help="Execute full-stack application generation from specification JSON")
    gen_app_parser.add_argument("spec_path", help="Path to project specification JSON file")
    gen_app_parser.add_argument("--out", "-o", help="Output directory for generated files", default=None)

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    runner = CommandRunner(workspace_dir)

    if args.command == "status":
        execute_status(runner)
    elif args.command == "onboard":
        execute_onboard(runner, args.project_name)
    elif args.command == "analyze":
        execute_analyze(runner, args.project_path)
    elif args.command == "create-feature":
        execute_create_feature(runner, args.feature_name, args.project)
    elif args.command == "security":
        execute_security(runner, args.project)
    elif args.command == "release":
        execute_release(runner, args.project)
    elif args.command == "generate":
        code = execute_generate(args.prompt, args.prompt_file, args.out, args.name)
        sys.exit(code)
    elif args.command == "validate":
        code = execute_validate(args.spec_path)
        sys.exit(code)
    elif args.command == "package":
        code = execute_package(args.project_path)
        sys.exit(code)
    elif args.command == "inspect":
        code = execute_inspect(args.project_path)
        sys.exit(code)
    elif args.command == "generate-app":
        code = execute_generate_app(args.spec_path, args.out)
        sys.exit(code)

if __name__ == "__main__":
    main()
