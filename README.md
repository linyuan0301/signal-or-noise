# SIGNAL OR NOISE — 你的借口鉴定仪

输入你的「等待理由」，AI 帮你判断哪些是真实信号、哪些是认知噪声，并给出一个行动指数和一句扎心结语。

## 安装

```bash
pip install -r requirements.txt
```

## 使用

```bash
export ANTHROPIC_API_KEY=你的key
python main.py
```

## 交互流程

1. 输入背景（一句话，例如「要不要辞职创业」）
2. 逐行输入等待理由（最多 10 条，空行结束）
3. 等待 AI 分析
4. 查看结果：每条理由的 SIGNAL/NOISE 判断 + 行动指数 + 刻薄结语
