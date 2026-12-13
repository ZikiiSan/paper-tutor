# Paper Tutor · 论文精读与深度教学

[下载 Paper Tutor](https://github.com/ZikiiSan/paper-tutor/raw/refs/heads/main/downloads/paper-tutor.zip) · [教学指令](skills/paper-tutor/SKILL.md) · [Python 示例](skills/paper-tutor/references/python.md) · [制作 HTML 讲义](skills/paper-tutor/references/handout.md)

Paper Tutor 帮你从零开始读论文。先弄清作者想解决什么，再看每章补上了哪一步论证。默认用中文教学，可以指定其他语言。

## 在 Codex 中使用

1. 解压技能包后，将 `paper-tutor` 文件夹复制到 `~/.codex/skills/`。如果你下载的是整个仓库，请复制其中的 [`skills/paper-tutor`](skills/paper-tutor) 文件夹。两种方式的入口都应为 `~/.codex/skills/paper-tutor/SKILL.md`。
2. 打开新会话，附上论文 PDF、正文或可访问的链接。
3. 选择一种读法。

**互动精读**

> $paper-tutor 请把我当成第一次接触这个领域的大学生。先梳理知识点，再讲第一个例子。讲完后只问一个问题，等我回答。

**检查一条推导**

> $paper-tutor 带我读第 2 节的证明。请区分作者的假设和你补充的推理，选一个边界情形用 Python 验证。

**直接生成讲义**

> $paper-tutor 一次性把全文整理成本地 HTML 讲义，包含逐章动机、知识点表、实验结果和带折叠提示的自测题。

## 一次追问是什么样的？

假设控制器有 20% 的机会交换左右指令。想让系统执行向右，按右有 80% 的成功率，按左只有 20%。

> 如果交换概率提高到 80%，你会怎样选择按键？

导师先等你说出理由，再针对你的推理给提示或改变条件。配套的 [Python 示例](skills/paper-tutor/references/python.md) 枚举 101 个翻转率，并解释哪些结论需要一般证明。

## 运行与输出

- 互动教学在对话中进行。完成约定范围后生成一份可离线打开的 HTML 讲义，默认不保存个人作答、评分或学习日志。
- [讲义生成器](skills/paper-tutor/scripts/build_lesson.py) 使用 Python 3 标准库。它读取可信的 HTML 正文和已保存的实验结果，不会运行嵌入的代码。复现具体论文的实验时，请按论文要求准备数据和依赖。
- 苏格拉底式追问的设计参考了 [Socratic Tutor](https://github.com/janestreet/agent_skills/blob/7c6715c29548a3b39d4a9545c698ee4fd17a7213/socratic-tutor/SKILL.md)。Paper Tutor 可单独安装。

## 本地生成讲义

[制作说明](skills/paper-tutor/references/handout.md) 中的 `$SKILL` 指向包含 `SKILL.md` 的目录。在仓库根目录使用 macOS 或 Linux 终端时，可以这样查看命令参数。

```sh
SKILL="$PWD/skills/paper-tutor"
python3 "$SKILL/scripts/build_lesson.py" --help
```

正文和实验输出使用 UTF-8 编码。生成器会保留已有文件，再次运行时请使用新的输出文件名。

## English quick start

Download the ZIP above and copy the extracted `paper-tutor` folder into `~/.codex/skills/`. Attach a paper in a new Codex conversation and try this prompt.

> $paper-tutor Teach me this paper in English. Start with the research question, work through one example, then ask me one question at a time. Check the math with Python where useful and produce an offline HTML handout at the end.
