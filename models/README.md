# Kronos 模型目录

此目录用于存放本地Kronos模型文件。

## 支持的模型格式
- PyTorch模型文件 (.bin, .pth)
- SafeTensors文件 (.safetensors)
- HuggingFace模型目录

## 目录结构建议
```
models/
├── kronos-base/          # Kronos基础模型
│   ├── model.safetensors
│   └── tokenizer.json
├── kronos-large/         # Kronos大模型
│   ├── model.safetensors
│   └── tokenizer.json
└── custom-model/         # 自定义模型
    ├── model.bin
    └── tokenizer.json
```

## 使用说明
1. 将模型文件放入对应子目录
2. 在WebUI中选择"使用本地模型"选项
3. 系统会自动检测并加载本地模型
