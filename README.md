# MP4转MP3转换器

一个简单易用的Python桌面应用程序，可以将MP4视频文件批量转换为MP3音频文件。

## 功能特点

- 🎥 支持单个和批量MP4文件转换
- 🎵 高质量MP3音频输出
- 📁 自定义输出目录
- 📊 实时转换进度显示
- ⚡ 多线程处理，不阻塞界面
- 🖥️ 友好的图形用户界面

## 系统要求

- Python 3.6 或更高版本
- Windows 10/11, macOS, 或 Linux
- FFmpeg（必需）

## 安装步骤

### 1. 安装Python
访问 [Python官网](https://www.python.org/downloads/) 下载并安装Python 3.6或更高版本。

### 2. 安装FFmpeg（必需）
**Windows**: 
访问 https://ffmpeg.org/download.html 下载Windows版本并安装

**macOS**: 
```bash
brew install ffmpeg
```

**Linux**: 
```bash
sudo apt update && sudo apt install ffmpeg
```

## 使用方法

### 启动程序
```bash
python run.py
```

### 图形界面操作

1. **添加文件**：点击"浏览"选择单个MP4文件，或点击"批量添加"批量选择
2. **设置输出目录**：点击"浏览"选择保存MP3文件的目录，默认为桌面
3. **开始转换**：点击"开始转换"按钮，程序将自动处理所有文件
4. **查看进度**：实时查看转换进度和状态

## 文件说明

- `run.py` - 主程序文件（唯一需要运行的文件）
- `README.md` - 使用说明

## 技术支持

如果遇到问题：
- 确保FFmpeg已安装并添加到系统PATH
- 确保Python版本为3.6或更高
- 重启电脑后再次尝试运行程序

## 注意事项

- 转换过程可能需要一些时间，取决于文件大小和数量
- 确保有足够的磁盘空间存储输出的MP3文件
- 大文件转换时建议关闭其他大型应用程序