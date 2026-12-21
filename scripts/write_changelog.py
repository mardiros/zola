import datetime
from importlib.metadata import version

header = (
    f"## {version('zola-ssg')}  - "
    f"Released on {datetime.datetime.now().date().isoformat()}"
)

with open("CHANGELOG.md.new", "w") as changelog:
    changelog.write(header)
    changelog.write("\n")
    changelog.write("* please write here")
    changelog.write("\n\n")
