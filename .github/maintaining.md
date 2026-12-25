# 维护个人主页

修改 `README.md` 就能更新简介。当前横幅是[海边](../assets/shore.svg)，照片嵌在 SVG 的 `image` 元素里。旧版[夜泊](../assets/night.svg)仍可使用。字体和图标来源见[素材说明](../assets/credits.md)。

[更新个人主页](https://github.com/HUAQAQHUA/HUAQAQHUA/actions/workflows/profile.yml) 每天运行一次，也可以在 Actions 页面手动运行。它只改动 `assets/activity.svg` 和 README 里标有 `posts` 与 `activity` 的区域。修改其他段落时保留这两组注释即可。

## 接入最近文章

1. 博客上线后，先确认公开 RSS 中只有希望展示的文章。
2. 在[主页仓库的 Actions 变量](https://github.com/HUAQAQHUA/HUAQAQHUA/settings/variables/actions)中创建 `BLOG_RSS_URL`，填入以 `https://` 开头、以 `/rss.xml` 结尾的公开订阅地址。
3. 运行一次「更新个人主页」，检查最近三篇文章的标题和链接。

无需给这个仓库添加博客仓库权限、数据库令牌或管理密码。删除变量后再次运行会隐藏文章列表。订阅临时不可用时会保留上次成功更新的内容。

## 统计口径

日历使用 GitHub 向本仓库工作流开放的贡献数据。统计语言时，以最近推送的最多 100 个自有公开非派生仓库为样本，排除本主页仓库，按主要语言统计项目个数。没有其他项目时自动隐藏语言排行。
