#!/usr/bin/env python3
"""
MP4转MP3转换器 - 简化版启动脚本
使用FFmpeg进行转换，无需额外依赖
"""

import os
import sys
import subprocess
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
import json
from pathlib import Path

class MP4toMP3Converter:
    def __init__(self, root):
        self.root = root
        self.root.title("MP4转MP3转换器")
        self.root.geometry("600x500")
        self.root.minsize(400, 300)
        
        # 检查FFmpeg并获取路径
        self.ffmpeg_path = self.get_ffmpeg_path()
        
        if not self.ffmpeg_path:
            self.show_ffmpeg_error()
            return
            
        # 创建界面
        self.setup_ui()
        
        # 文件列表
        self.file_list = []
        self.is_converting = False
    
    def get_ffmpeg_path(self):
        """获取FFmpeg可执行文件路径"""
        # 检查系统PATH
        try:
            subprocess.run(['ffmpeg', '-version'], 
                         capture_output=True, check=True, timeout=5)
            return 'ffmpeg'
        except (FileNotFoundError, subprocess.CalledProcessError):
            pass
        
        # 查找常见安装位置
        possible_paths = [
            r"C:fmpeginfmpeg.exe",
            r"C:fmpegfmpeg.exe",
            r"C:fmpeg-latest-win64-gpl-v7.0fmpeg.exe",
            r"C:fmpeg-latest-win64-gpl-v7.0infmpeg.exe",
            r"C:fmpeg-7.0.2-essentials_buildinfmpeg.exe",
            r"C:fmpeg-7.0.2-essentials_buildfmpeg.exe",
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                return path
        
        # 从PATH环境变量中查找
        path_env = os.environ.get('PATH', '')
        for path_dir in path_env.split(os.pathsep):
            ffmpeg_path = os.path.join(path_dir.strip(), 'ffmpeg.exe')
            if os.path.exists(ffmpeg_path):
                return ffmpeg_path
        
        return None
    
    def show_ffmpeg_error(self):
        """显示FFmpeg错误信息"""
        messagebox.showerror("FFmpeg未找到", 
                           "未检测到FFmpeg，请确保已安装FFmpeg并添加到系统PATH\n\n"
                           "您已安装FFmpeg 7.0.2，请重启电脑或重启此程序")
        self.root.quit()
    
    def setup_ui(self):
        """设置用户界面"""
        # 主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(3, weight=1)
        
        # 标题
        title_label = ttk.Label(main_frame, text="MP4转MP3转换器", 
                               font=('Arial', 16, 'bold'))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # 文件选择
        file_frame = ttk.LabelFrame(main_frame, text="文件选择", padding="5")
        file_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        file_frame.columnconfigure(1, weight=1)
        
        ttk.Label(file_frame, text="选择MP4文件:").grid(row=0, column=0, sticky=tk.W)
        
        self.file_entry = ttk.Entry(file_frame, width=50)
        self.file_entry.grid(row=0, column=1, padx=5, sticky=(tk.W, tk.E))
        
        ttk.Button(file_frame, text="浏览", command=self.browse_file).grid(row=0, column=2)
        ttk.Button(file_frame, text="批量添加", command=self.browse_multiple_files).grid(row=0, column=3, padx=5)
        
        # 输出目录
        output_frame = ttk.LabelFrame(main_frame, text="输出设置", padding="5")
        output_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        output_frame.columnconfigure(1, weight=1)
        
        ttk.Label(output_frame, text="输出目录:").grid(row=0, column=0, sticky=tk.W)
        
        self.output_entry = ttk.Entry(output_frame, width=50)
        self.output_entry.grid(row=0, column=1, padx=5, sticky=(tk.W, tk.E))
        self.output_entry.insert(0, os.path.expanduser("~\Desktop"))
        
        ttk.Button(output_frame, text="浏览", command=self.browse_output_dir).grid(row=0, column=2)
        
        # 文件列表
        list_frame = ttk.LabelFrame(main_frame, text="文件列表", padding="5")
        list_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S))
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)
        
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        self.file_listbox = tk.Listbox(list_frame, height=8, yscrollcommand=scrollbar.set)
        self.file_listbox.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.config(command=self.file_listbox.yview)
        
        # 按钮和进度
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=4, column=0, columnspan=3, pady=(10, 0))
        
        ttk.Button(button_frame, text="移除选中", command=self.remove_selected).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="清空列表", command=self.clear_list).pack(side=tk.LEFT, padx=5)
        
        # 进度条
        progress_frame = ttk.Frame(main_frame)
        progress_frame.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(10, 0))
        progress_frame.columnconfigure(0, weight=1)
        
        self.progress_bar = ttk.Progressbar(progress_frame, mode='determinate')
        self.progress_bar.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5))
        
        self.progress_label = ttk.Label(progress_frame, text="就绪")
        self.progress_label.grid(row=0, column=1)
        
        # 转换按钮
        ttk.Button(main_frame, text="开始转换", 
                  command=self.start_conversion).grid(row=6, column=0, columnspan=3, pady=10)
    
    def browse_file(self):
        filename = filedialog.askopenfilename(
            title="选择MP4文件",
            filetypes=[("MP4文件", "*.mp4"), ("所有文件", "*.*")]
        )
        if filename:
            self.file_entry.delete(0, tk.END)
            self.file_entry.insert(0, filename)
            self.add_file_to_list(filename)
    
    def browse_multiple_files(self):
        filenames = filedialog.askopenfilenames(
            title="选择多个MP4文件",
            filetypes=[("MP4文件", "*.mp4"), ("所有文件", "*.*")]
        )
        for filename in filenames:
            self.add_file_to_list(filename)
    
    def browse_output_dir(self):
        directory = filedialog.askdirectory(title="选择输出目录")
        if directory:
            self.output_entry.delete(0, tk.END)
            self.output_entry.insert(0, directory)
    
    def add_file_to_list(self, filepath):
        if filepath not in self.file_list:
            self.file_list.append(filepath)
            filename = os.path.basename(filepath)
            self.file_listbox.insert(tk.END, filename)
    
    def remove_selected(self):
        selection = self.file_listbox.curselection()
        if selection:
            index = selection[0]
            self.file_listbox.delete(index)
            del self.file_list[index]
    
    def clear_list(self):
        self.file_listbox.delete(0, tk.END)
        self.file_list.clear()
    
    def start_conversion(self):
        if not self.file_list:
            messagebox.showwarning("警告", "请先添加MP4文件！")
            return
        
        if self.is_converting:
            messagebox.showwarning("警告", "转换正在进行中！")
            return
        
        output_dir = self.output_entry.get()
        if not output_dir:
            messagebox.showwarning("警告", "请选择输出目录！")
            return
        
        if not os.path.exists(output_dir):
            try:
                os.makedirs(output_dir)
            except Exception as e:
                messagebox.showerror("错误", f"无法创建输出目录: {str(e)}")
                return
        
        self.is_converting = True
        self.progress_bar['maximum'] = len(self.file_list)
        self.progress_bar['value'] = 0
        
        # 在新线程中开始转换
        thread = threading.Thread(target=self.convert_files)
        thread.daemon = True
        thread.start()
    
    def convert_files(self):
        try:
            success_count = 0
            for i, input_file in enumerate(self.file_list):
                if not os.path.exists(input_file):
                    self.update_progress(f"文件不存在: {input_file}")
                    continue
                
                output_dir = self.output_entry.get()
                filename = os.path.basename(input_file)
                name_without_ext = os.path.splitext(filename)[0]
                output_file = os.path.join(output_dir, f"{name_without_ext}.mp3")
                
                self.update_progress(f"正在转换: {filename}")
                
                try:
                    self.convert_single_file(input_file, output_file)
                    success_count += 1
                    self.update_progress(f"完成: {filename}")
                except Exception as e:
                    self.update_progress(f"失败: {filename} - {str(e)}")
                
                self.progress_bar['value'] = i + 1
            
            self.is_converting = False
            self.convert_button.config(state='normal')
            self.update_progress(f"转换完成！成功: {success_count}/{len(self.file_list)}")
            
            if success_count > 0:
                messagebox.showinfo("完成", f"转换完成！成功: {success_count}/{len(self.file_list)}")
            else:
                messagebox.showwarning("完成", "转换完成，但没有文件成功转换")
            
        except Exception as e:
            self.is_converting = False
            self.convert_button.config(state='normal')
            self.update_progress(f"转换出错: {str(e)}")
            messagebox.showerror("错误", f"转换过程中出现错误: {str(e)}")
    
    def convert_single_file(self, input_file, output_file):
        """使用FFmpeg转换单个文件"""
        try:
            cmd = [
                self.ffmpeg_path,
                '-i', input_file,
                '-vn',
                '-acodec', 'libmp3lame',
                '-q:a', '2',
                '-y',
                output_file
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
            
            if result.returncode != 0:
                error_msg = result.stderr.strip() if result.stderr else "未知错误"
                raise Exception(f"FFmpeg转换失败: {error_msg}")
                
        except subprocess.TimeoutExpired:
            raise Exception("转换超时（超过10分钟）")
        except FileNotFoundError:
            raise Exception(f"未找到FFmpeg: {self.ffmpeg_path}")
    
    def update_progress(self, message):
        def update():
            self.progress_label.config(text=message)
            self.root.update_idletasks()
        self.root.after(0, update)

def check_ffmpeg():
    """检查FFmpeg是否可用"""
    try:
        subprocess.run(['ffmpeg', '-version'], capture_output=True, check=True, timeout=5)
        return True
    except (FileNotFoundError, subprocess.CalledProcessError):
        return False

def main():
    root = tk.Tk()
    app = MP4toMP3Converter(root)
    root.mainloop()

if __name__ == "__main__":
    main()