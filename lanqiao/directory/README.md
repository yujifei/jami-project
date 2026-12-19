# LanQiao 私有用户名目录

服务只实现蓝桥需要的 Jami 查名、反查和带签名注册。账号密钥由客户端生成。目录不保存私钥、聊天内容或注册请求的 owner 字段。SQLite 存储规范化用户名、账号 ID、公钥和签名。每个用户名和账号 ID 都有唯一约束。重复提交同一映射是幂等操作。

## 服务端

本实施例面向 Ubuntu 24.04、systemd、Nginx、Python 3 和 libgnutls28-dev。使用已有的有效 HTTPS 站点。仅对外开放 HTTPS，不要暴露后端端口。

1. 将 directory.py 和 verify.c 放入由 root 管理的 /opt/lanqiao-directory。在该目录编译校验库。

       gcc -O2 -Wall -fPIC -shared -Wl,-z,relro,-z,now -o verify.so verify.c -lgnutls

2. 生成独立的 32 字节随机访问凭据，保存为 64 位小写十六进制。只在初次安装时创建，不要覆盖在用凭据。

       install -d -m 700 /etc/lanqiao-directory
       (umask 077 && set -C && openssl rand -hex 32 > /etc/lanqiao-directory/token)

3. 将 lanqiao-directory.service 复制到 /etc/systemd/system，执行 systemctl daemon-reload 和 systemctl enable --now lanqiao-directory。服务只监听 127.0.0.1:19141。应备份 /var/lib/lanqiao-directory/names.sqlite3 并限制访问。

4. 在 Nginx 的 http 块内设置下列限流区域。将 nginx-location.conf 的内容包含在受信任的 HTTPS server 块内。先执行 nginx -t 再平滑重载。该路径不得重定向或转发到其他主机。确保证书自动续期。该位置已关闭访问日志，故障日志仍可能包含请求路径。

       limit_req_zone $binary_remote_addr zone=lanqiao_directory:1m rate=20r/s;

## 客户端

在仓库外的构建配置中加入 directory_url、directory_token 和 network_id。目录 URL使用 https://chat.example.org/lanqiao/v1 的格式，目录令牌使用上述访问凭据。网络编号见主仓库说明。从主仓库按 README 生成两端的本地配置。生成的 lanqiao_directory.h 不进入 Git。私有安装包含可提取的共享凭据，只有受信设备可以获得安装包。轮换凭据时要同步更新客户端。

## 检查

未认证查询应返回 401。认证后，未知名字返回 404，格式错误返回 400。注册要求与 Jami ID 匹配的账号公钥及用户名签名。冲突返回 409。请把 Nginx 目录 location 的 include 写进证书续期使用的站点模板。运行续期脚本后，检查经公网 HTTPS 查询随机合法名字时返回的 JSON 中 error 等于 "Not found"。HTML 404 表示请求没有到达目录。私有客户端不会回退到公共目录查名。
