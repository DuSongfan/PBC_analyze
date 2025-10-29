## 人力资源AI分析在Linux自启动安装说明

### 操作流程
- 使用conda创建虚拟环境：pbc_analyze
- 把restapi_pbc_analyze.service上传到/usr/lib/systemd/system/ 目录下(执行以下代码)
- cd /data/workspace/vscode/vscodeProjects/pbc_analyze/script
- cp restapi_pbc_analyze.service /usr/lib/systemd/system/
- 重新加载 systemd 配置，启用并启动服务(执行以下代码)
- systemctl daemon-reload
- systemctl enable restapi_pbc_analyze.service
- systemctl start restapi_pbc_analyze.service
- systemctl status restapi_pbc_analyze.service
- 查看日志：
- sudo journalctl -u pbc_analyze.service -f