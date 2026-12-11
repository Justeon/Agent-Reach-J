# Muse 补缺口模式（Agent-Reach-J）

本 Fork 只作为 Muse 的后备补缺口工具，不替代 Muse 已有能力。

## 路由
- Muse 已有能力优先：GitHub 连接器、普通网页搜索/阅读、X/Instagram/Facebook/Threads 等已有连接器或浏览器、已连接账号。
- Agent Reach 只补：B站、V2EX、YouTube 字幕/视频信息、linux.do（Discourse 公开 JSON，只读免登录；Cloudflare 可能拦机房 IP，报错不重试）。
- 小红书、Reddit 用户不用，已移除暴露，不登录、不测试。
- 代码层已只注册以上 4 个渠道；其他上游渠道（xiaohongshu/reddit/github/web/twitter/facebook/instagram/linkedin/boss/xueqiu/xiaoyuzhou）不暴露。

## 安全边界
- 只读：不发帖、不评论、不点赞、不私信、不关注。
- 登录渠道（如 B站字幕）优先小号，由用户本人在专用浏览器手动登录；不索要密码/Cookie/Key。
- 默认禁止自动复制用户主浏览器登录态（session_reuse 已加门控，需显式环境变量 AGENT_REACH_ALLOW_SESSION_REUSE=1 才允许，默认不开）。
- 安装与状态隔离在专用 HOME 下的 ~/.agent-reach/，不写入用户主目录配置。
