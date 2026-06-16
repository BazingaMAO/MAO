# AGENTS.md

## use-aka
- 当前项目目录对应的运行环境必须可使用全局 `use-aka` skill；若本机尚未安装 CLI，执行 `npx --registry=http://registry.npm.bilibili.co/ -y @bilibili/aka-cli install`；若 CLI 检测到内部 registry 有更新，允许它执行同一条命令先完成自更新；若仅 skill 缺失，执行 `akasha skill install use-aka`。
- 当需要用户预览时，遵循 `use-aka`。
- 当需要发布时，遵循 `use-aka`。

## Codex Permission Gate
- 对 Codex 而言，`akasha template create`、`akasha dev`、`akasha publish` 都视为需要网络或浏览器相关权限的命令。
- 如果你是 Codex，遇到创建、预览、发布需求时，第一条回复就要先说明将使用对应 CLI 流程，并先向用户请求批准；不要等到命令执行到一半、已经写出部分文件后再补问。
- `akasha template create` 如果在 `init` / 依赖安装 / git 初始化阶段失败或被中断，CLI 会自动删除已生成一半的项目目录；恢复时应从头重跑，而不是在残留目录上继续。

## Publish Path Rules
- 目录发布必须通过 `akasha publish` 触发；当当前工作区存在 `package.json` 且定义了 `build` script 时，CLI 会在上传前强制执行一次 build，并自动注入 path 发布所需的 `AKASHA_ASSETS_PREFIX` 与 `VITE_AKASHA_ASSETS_PREFIX`。
- 目录发布目标不能直接是包含 `aka.config.json` 的工作区根目录；必须先把可发布内容收敛到专门的子目录，例如 `dist/`，再发布那个目录。
- 只有在当前工作区存在 `package.json` 且定义了 `build` script 时，目录发布才会自动 build；否则默认报错，只有用户显式确认后才可使用 `akasha publish --force` 跳过 build。
- 如果你是 Agent，遇到需要 `--force` 的目录发布，必须先警告用户 path / asset 风险并等待确认，不能自行继续。
- 单个 HTML 文件发布不会触发 build，必须提醒用户检查页面跳转和资源路径是否为相对路径，并推荐优先使用模板创建项目。
- 如果当前项目是裸项目，必须显式处理 path 发布逻辑：
- 静态资源 public path、CDN 前缀都要基于 `AKASHA_ASSETS_PREFIX` 或 `VITE_AKASHA_ASSETS_PREFIX`
- 如果项目带 SPA 路由，必须使用 `HashRouter`；不要使用 `BrowserRouter`、basename，或任何依赖服务端 path 回退的方案
- 如果项目是 Vite，默认优先让 `base` 指向 `AKASHA_ASSETS_PREFIX`
- 不允许假设生产访问路径仍然挂在域名根 `/`；path 发布下硬编码绝对路径通常会导致线上跳转或资源加载失败。

## Project Scope
- 如果是通过 `akasha template create ...` 创建的项目，创建完成后先进入对应项目目录，再开始后续开发。
- 除非用户明确要求修改外层仓库或其他目录，否则所有前端开发、调试、预览、发布动作都应在当前应用目录内完成。

## Placeholder
- 其他代码强约束后续可继续补充到这个文件。
