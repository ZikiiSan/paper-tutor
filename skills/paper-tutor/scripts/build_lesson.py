#!/usr/bin/env python3
"""Build an offline handout from a tutor-authored HTML fragment. Never run lesson code."""

import argparse
import base64
from html import escape
from html.parser import HTMLParser
from pathlib import Path
import re
import sys


TEMPLATE = Path(__file__).resolve().parents[1] / "assets" / "lesson.html"
MARKER = re.compile(r"<!--\s*(experiment|image)\s*:\s*(.*?)\s*-->", re.DOTALL)
SLOT = re.compile(r"\{\{(TITLE|SOURCE|LEAD|TOC|BODY)\}\}")
MIME = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp"}


def local_file(directory, name):
    path = directory / name
    if not name or Path(name).name != name or path.is_symlink() or not path.is_file():
        raise ValueError(f"请检查同目录内的文件名 {name!r}")
    return path


def embed(directory, marker):
    kind, arg = marker.groups()
    if kind == "image":
        name, _, alt = arg.partition("|")
        path = local_file(directory, name.strip())
        mime = MIME.get(path.suffix.lower())
        if not mime or not alt.strip():
            raise ValueError("插图需要 PNG、JPEG 或 WebP 文件及替代文字")
        data = base64.b64encode(path.read_bytes()).decode("ascii")
        return f'<img alt="{escape(alt.strip())}" src="data:{mime};base64,{data}">'

    code = local_file(directory, arg + ".py")
    transcript = local_file(directory, arg + ".txt")
    if transcript.stat().st_mtime_ns < code.stat().st_mtime_ns:
        raise ValueError(f"{code.name} 已修改，请重新运行后保存实际输出")
    source = code.read_text(encoding="utf-8").rstrip()
    output = transcript.read_text(encoding="utf-8").rstrip()
    if not source or not output:
        raise ValueError(f"缺少实验 {arg} 的代码或输出")
    return (
        '<figure class="experiment"><figcaption>Python 实验 · '
        + escape(code.name) + '</figcaption><details><summary>查看 Python 源码</summary>'
        + '<pre><code>' + escape(source) + '</code></pre></details>'
        + '<p class="result-label">实际输出</p><pre class="result">'
        + escape(output) + '</pre></figure>'
    )


class Outline(HTMLParser):
    """Check navigation and catch common offline authoring errors, not a sanitizer."""

    def __init__(self):
        super().__init__()
        self.ids = set()
        self.links = set()
        self.headings = []
        self.heading = None
        self.text = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in {"html", "head", "body", "h1", "base", "script", "link", "iframe",
                   "object", "embed", "form", "style", "meta"}:
            raise ValueError(f"请只提供静态讲义正文，去掉 <{tag}>")
        for key, value in attrs.items():
            if key.startswith("on") or key in {"srcset", "poster"}:
                raise ValueError(f"不支持属性 {key}")
            if key in {"style", "fill", "stroke", "filter", "clip-path", "mask"}:
                for target in re.findall(r"url\s*\(([^)]*)\)", value or "", re.I):
                    if not target.strip(" \t\n\"'").startswith("#"):
                        raise ValueError("样式不能引用外部资源，请改用内嵌图形")
            if key == "src" and not (value or "").startswith("data:image/"):
                raise ValueError("请通过 image 标记嵌入本地图片")
            if key in {"href", "xlink:href"}:
                if (value or "").startswith("#"):
                    self.links.add(value[1:])
                elif tag != "a" or not (value or "").startswith(("https://", "http://")):
                    raise ValueError(f"无效的链接或外部依赖 {value!r}")
        anchor = attrs.get("id")
        if "id" in attrs:
            if not anchor or anchor.startswith("pt-") or re.search(r"\s|#", anchor) or anchor in self.ids:
                raise ValueError(f"重复、保留或无效的 id {anchor!r}")
            self.ids.add(anchor)
        if tag == "h2":
            if not anchor or self.heading is not None:
                raise ValueError("每个 h2 需要唯一的 id 和结束标签")
            self.heading, self.text = anchor, []
        if tag == "img" and not attrs.get("alt"):
            raise ValueError("请为插图提供替代文字")

    def handle_data(self, data):
        if self.heading is not None:
            self.text.append(data)

    def handle_endtag(self, tag):
        if tag == "h2":
            title = "".join(self.text).strip()
            if not self.heading or not title:
                raise ValueError("请检查 h2 标题及其起止标签")
            self.headings.append((self.heading, title))
            self.heading = None

    def toc(self):
        self.close()
        if self.heading is not None or not self.headings:
            raise ValueError("需要完整的 h2 章节标题")
        if self.links - self.ids:
            raise ValueError(f"找不到锚点 {sorted(self.links - self.ids)}")
        return "<ol>" + "".join(
            f'<li><a href="#{escape(anchor)}">{escape(title)}</a></li>'
            for anchor, title in self.headings
        ) + "</ol>"


def build(args):
    if args.body.resolve() == args.output.resolve() or args.output.suffix.lower() != ".html":
        raise ValueError("请使用与正文源文件不同的 .html 输出路径")
    body = args.body.read_text(encoding="utf-8")
    body = MARKER.sub(lambda match: embed(args.body.parent, match), body)
    if re.search(r"<!--\s*(?:experiment|image)\b", body, re.I):
        raise ValueError("请检查未完成的 experiment 或 image 标记")
    outline = Outline()
    outline.feed(body)
    values = dict(TITLE=escape(args.title), SOURCE=escape(args.source), LEAD=escape(args.lead),
                  BODY=body, TOC=outline.toc())
    template = TEMPLATE.read_text(encoding="utf-8")
    if set(SLOT.findall(template)) != set(values):
        raise ValueError("讲义模板缺少必要的插槽")
    page = SLOT.sub(lambda m: values[m.group(1)], template)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as handle:
        handle.write(page)
    print(f"已生成 {len(outline.headings)} 节讲义 · {args.output.resolve()}")


def main():
    parser = argparse.ArgumentParser(description="将可信的 HTML 正文和本地实验结果整合成单文件讲义。")
    parser.add_argument("body", type=Path, help="UTF-8 正文片段")
    parser.add_argument("--title", required=True, help="讲义标题")
    parser.add_argument("--source", required=True, help="论文信息与覆盖范围")
    parser.add_argument("--lead", required=True, help="一句话交代研究问题")
    parser.add_argument("-o", "--output", type=Path, required=True, help="新建的 HTML 文件路径")
    try:
        build(parser.parse_args())
    except (OSError, ValueError) as exc:
        print(f"讲义生成失败 · {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
