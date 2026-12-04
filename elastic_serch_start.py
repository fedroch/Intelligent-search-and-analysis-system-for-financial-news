from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

def main():
    base = Path.home() / "elastic"
    installation = base / "elastic-start-local"
    start = installation / "start.sh"

    subprocess.run(["docker", "version", "--format", "{{.Server.Version}}"], check=True)
    subprocess.run(["docker", "compose", "version"], check=True)

    if start.is_file():
        subprocess.run(["bash", str(start)], cwd=installation, check=True)
    elif installation.exists():
        sys.exit(f"В каталоге {installation} отсутствует start.sh. Проверь установку.")
    else:
        base.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory() as temp:
            installer = Path(temp) / "start-local.sh"
            subprocess.run(
                ["curl", "-fsSL", "https://raw.githubusercontent.com/elastic/start-local/main/start-local.sh", "-o", str(installer)],
                check=True,
            )
            subprocess.run(["sh", str(installer), "--esonly"], cwd=base, check=True)

    print(f"Elasticsearch: http://localhost:9200\nНастройки и пароль: {installation / '.env'}")


if __name__ == "__main__":
    try:
        main()
    except FileNotFoundError as error:
        sys.exit(f"Не найдена команда: {error.filename}")
    except subprocess.CalledProcessError as error:
        sys.exit(f"Команда {' '.join(error.cmd)} код ошибки: {error.returncode}.")
