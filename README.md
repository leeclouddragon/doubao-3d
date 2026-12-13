# 豆包 3D · V14

基于豆包头像制作的非官方 Blender 半身习作。可以转动模型、调整表情、检查网格和重新打光。脸部使用顶点色，头发和衣物使用几何与程序材质，无需下载外部贴图。

**[在线旋转模型](https://leeclouddragon.github.io/doubao-3d/)　·　[下载 Blender 工程](https://github.com/leeclouddragon/doubao-3d/releases/download/v14.0.0/doubao-v14.blend)　·　[查看建模脚本](scripts/history/)**

<a href="https://leeclouddragon.github.io/doubao-3d/"><img src="docs/portrait.jpg" alt="豆包 V14 的 Blender 渲染图" width="540"></a>

## 打开模型

使用 Blender 5.2.1 LTS 打开 [doubao-v14.blend](model/doubao-v14.blend)。默认是转台场景第 919 帧。按空格播放，按 F12 渲染。无需启用自动运行脚本。

| 想看什么 | 操作 |
| --- | --- |
| 正脸、侧脸、背面 | 转台场景分别跳到 901、937、973 帧 |
| 连续旋转一周 | 播放第 901 至 1044 帧 |
| 方形头像 | 切到「方形头像 3072」场景 |
| 头部动作 | 切到「原转头动作」场景 |
| 侧脸细节 | 查看 Ear &#124; tucked side 的耳轮和耳垂 |

这是半身造型研究。侧后方轮廓含人工推定，工程未包含全身骨骼和语音口型系统。

## 脚本和网页

[scripts/history](scripts/history/) 保留了模型内嵌的 20 个 Python 脚本及 4 份几何参数，供研究建模过程。早期脚本依赖旧版场景和未公开的参考图，无法从空场景一键重建。请直接编辑已完成的 Blender 工程。

从仓库根目录运行以下命令可以重新导出网页网格并启动本地预览。需要 Blender 命令行和 Python 3。

```sh
blender -b model/doubao-v14.blend --python-exit-code 1 -P scripts/export_mesh.py
python3 -m http.server 8000 --bind 127.0.0.1 --directory docs
```

打开 [本地预览](http://127.0.0.1:8000/)，拖动旋转，滚轮缩放，可切换彩色、灰模和线框。网页为简化预览，完整毛发和材质请在 Blender 查看。

## 授权范围

本项目为个人非官方习作，与豆包官方无隶属或合作关系。原角色形象、名称及商标的相关权益归各自权利人。公开本工程不代表获得官方授权。仓库中的原创脚本按 [MIT 许可](scripts/LICENSE) 提供，该许可不涵盖角色形象、网格、工程文件、几何数据或渲染图。使用相关资产前请自行确认所需授权。
