# 本地更新 · Local updates

[中文首页](../README.zh-CN.md) · [English home](../README.md) · [更新工具 / Updater](../tools/update.py) · [共享清单 / Shared sources](../skills.sources.json)

## 更新规范库和 Skill · Update both

需要 Git 和 Python 3.10+。从克隆的仓库根目录运行。第一次同步会安装内置维护 Skill 和两份交接报告模板。默认目录为 `.local/skills/`，仅供本地使用。需要助手直接读取时，用 `--dest` 指向它的 Skill 根目录。

Use Git and Python 3.10+ from the root of the clone. The first sync installs the maintenance skill and both handoff report templates. The default `.local/skills/` is a local copy. Use `--dest` to install into a directory your assistant reads.

```sh
python tools/update.py
python tools/update.py --apply --expect "<Preview ID>"
```

将 `<Preview ID>` 替换为第一条命令输出的校验值。它涵盖规范库的起止提交、目标目录、现有安装文件摘要与版本记录，以及各 Skill 的来源、版本和待安装内容。应用时会重新抓取来源，值有变化就停止。省略 `--expect` 时会直接采用当次取得的版本。该校验值仅用于比对两次结果，来源仍需人工审阅。

Replace `<Preview ID>` with the value printed by the first command. It covers the starting and target library commits, destination, current file digests and installation records, plus the source, revision and proposed contents of each skill. A mismatch stops the update before installation. Omitting `--expect` accepts the newly fetched versions. Review sources separately.

预览会抓取 `origin/main` 和配置的外部来源，显示提交、文件增删与修改，保留工作区和安装目录原样。只允许干净的 `main` 分支快进，遇到未提交改动、本地领先或历史分叉时停止。检查完所有来源和目标后，先更新规范库，再逐个安装 Skill。不会推送、提交或运行下载的 Skill。

Preview fetches `origin/main` and configured sources, then lists revisions and file changes. It leaves the working tree and install directory untouched. Applying fetches again, so moving branches can change between runs. The tool requires clean, fast-forwardable `main`. It checks sources and destinations before updating the library, then installs skills individually. It never commits, pushes or runs downloaded skills.

## 指定目录或只同步 Skill · Custom destination or skills only

下面示例使用 PowerShell 7。每次指定同一个目标目录。省略 `--skills-only` 即可同时更新规范库。

This PowerShell 7 example uses the current library files, including uncommitted edits. Repeat the same destination on each run. Omit `--skills-only` to update the library too.

```powershell
python tools/update.py --skills-only --dest "$HOME/.codex/skills"
python tools/update.py --skills-only --dest "$HOME/.codex/skills" --apply --expect "<Preview ID>"
```

`--skills-only` 直接使用当前工作区的规范文件，包括尚未提交的改动。配置外部来源时仍需联网。使用 ZIP 下载的规范库也可以这样同步 Skill。

External sources still require network access. Skills-only mode also works with a downloaded ZIP of the library.

## 接入其他项目 · Add an external skill

团队在[共享清单](../skills.sources.json)中评审来源。个人在仓库根目录新建 `skills.local.json`，Git 会忽略它。两份清单会合并，默认均无第三方来源。以下是虚构示例，使用前替换为已审阅的公开 GitHub 项目，核对许可、脚本及引用文件。

Review team sources in the [shared list](../skills.sources.json). For personal additions create a Git-ignored `skills.local.json` at the root. Both lists are combined with no third-party defaults. Replace the fictional values below with a reviewed public GitHub project. Check its license, scripts and references first.

```json
[
  {
    "repo": "example-org/example-project",
    "ref": "main",
    "path": "skills/example-review"
  }
]
```

- `repo` 填 GitHub 的所有者和仓库名。用分支跟随更新，用标签选择版本。 / Set the GitHub owner and repository. Use a branch to follow changes or a tag to select a release.
- `path` 指向含 `SKILL.md` 的子目录，末段即安装名，使用小写字母、数字和连字符。只复制该目录中的普通文件。重名、链接、子模块和缺少入口的目录会被拒绝。 / Point to a subdirectory containing `SKILL.md`. Its last component is the install name, using lowercase letters, digits and hyphens. Only regular files in that directory are copied. Duplicate names, links, submodules and missing entry files stop the update.

## 冲突与恢复 · Conflicts and recovery

每个安装目录的 `.vibe-source.json` 记录来源、安装版本与文件摘要。遇到手工改动或内容不同的未托管目录，先用新目录同步并比较差异，保留个人修改。移出清单只停止后续同步，已有副本仍保留。

Each installation has a `.vibe-source.json` with the source, installed revision and file hashes. For local edits or a different unmanaged copy, sync to a fresh directory and compare before merging your changes. Removing a source stops future syncs and leaves its files in place.

更新前可备份目标目录。各 Skill 独立替换，写入中断时规范库和前面的 Skill 可能已更新。检查输出和残留的 `.previous-*` 目录，恢复备份或解决问题后重跑。外部版本回退可改选已审阅的旧标签，重新预览并应用。

Back up the destination before updating. A write failure can leave the library and earlier skills updated. Inspect the output and any remaining `.previous-*` directory. Restore a backup or correct the issue and run again. To roll back an external skill, select a reviewed earlier tag, preview and apply.

## 离线锁定与恢复 · Offline locks and recovery

在确认要保留的版本时导出一份预览。用新的文件名，保存在仓库和安装目录之外。下面从当前工作区打包，完整更新时可去掉 `--skills-only`。导出的是待安装组合，若要保留旧组合，请在升级前为旧版本留存锁文件。

Export a preview of the versions you want to keep. Choose a new file outside the checkout and destination. Omit `--skills-only` to capture the incoming library version. Export records the proposed set. Save the old set while it is available.

```sh
python tools/update.py --skills-only --save-lock ../skills-v1.lock.json
python tools/update.py --restore-lock ../skills-v1.lock.json --dest .local/recovered
python tools/update.py --restore-lock ../skills-v1.lock.json --dest .local/recovered --apply --expect "<Preview ID>"
```

使用第二条命令产生的 ID。锁文件包含来源、版本、文件内容和 SHA-256 摘要，可能包含个人配置来源的文件。请私下保管，仅恢复可信文件。摘要检查内容是否匹配，不能认证发布者。恢复无需联网，不改变规范库分支，也不会清理清单外的目录。需要精确组合时使用全新目录，核对后再切换。原目录恢复沿用手工修改保护。仅版本变化时也会更新安装记录。

Use the ID from the second command. The lock contains sources, revisions, file contents and SHA-256 digests, including personal additions. Keep it private. Restore only trusted files. Digests check consistency without authenticating publishers. Recovery works offline and leaves the library branch and unrelated directories alone. Choose a fresh destination to recreate the exact set and verify before switching. In-place recovery retains edit protection. A revision-only change also refreshes the installation record.

## GitHub Actions

手动运行 [Check standards](../.github/workflows/check.yml) 会在临时运行环境试装共享清单。结果见工作流日志。它无法修改个人电脑上的副本，用户仍需在本地运行更新命令。

Running [Check standards](../.github/workflows/check.yml) manually tests the shared list on a temporary runner. Review the workflow log. Run the local commands separately to update your machine.
