蓝桥 · LanQiao
===============

基于 Jami 的 Windows 和 Android 客户端。此分支采用蓝桥图标和中文名称，
默认开启局域网 DHT 节点发现，关闭链接预览，减少调试日志中的消息内容。
Android 默认使用常驻服务。局域网发现不等于公开广播账号，也不保证所有连接都能直连。

获取源码
--------

::

    git clone --branch lanqiao https://github.com/yujifei/jami-project.git
    cd jami-project
    git submodule update --init client-qt client-android
    git -C client-qt submodule update --init daemon
    git -C client-android submodule update --init daemon

请按各客户端上游构建说明安装依赖并初始化其余子模块。
Windows 和 Android 分别固定到各自验证过的核心版本，请保留子模块提交。
顶层 daemon 引用 Windows 对应的核心。Windows 构建使用 Qt、MSVC x64，
关闭 WebEngine 和崩溃上报。Android 使用 ARM64 的 noPushRelease 变体。

私有构建（可选）
----------------

默认使用上游 Jami 网络服务。私有部署可在源码目录之外创建 JSON 文件，
设置 bootstrap、turn、username、realm、password 五个字符串字段。
前两个字段使用主机名和端口，例如 bootstrap.example.org:4222 和 relay.example.org:3478。
使用可打印 ASCII 字符，中转密码至少 16 个字符。在编译前运行 Python 3.10 或以上版本::

    python lanqiao/configure.py client-qt/daemon ../private.json
    python lanqiao/configure.py client-android/daemon ../private.json

生成的 lanqiao_local.h 和 private_relay.inc 仅留在本地并已被 Git 忽略。
修改设置后请清理并重新编译核心。私有构建中的凭据可以被提取，只适合受信设备。
自定义引导和中转服务不会将账号隔离在私有网络中。请勿发布含凭据的安装包。
本项目沿用各上游组件的许可条款。


私有用户名目录
--------------

目录与 DHT 引导、TURN 中转各自独立。未生成私有配置时仍使用 Jami 公共目录。
自建部署请参阅 lanqiao/directory/README.md，并在上述 JSON 增加 directory_url 和
directory_token、network_id。两个客户端的核心都要配置并重新编译。私有版只在指定目录中
注册和查询普通用户名，不回退到官方目录，不支持跨目录的用户名查询。
同名不代表同一人。首次联系建议核对 Jami ID。仅切换目录不会迁移旧用户名，
也不影响现有身份密钥。

邀请制与多设备登录
------------------

要启用邀请制，在私有配置中设置 invite_only 为 true，并提供 bootstrap、turn、realm、
directory_url、directory_token 和 network_id。此时忽略静态中转用户名和密码。
客户端通过成员认证获得临时中转凭据。服务端需提供 /challenge、/join、/session
以及 /vault/save、/vault/start、/vault/open 接口。仓库中的基础目录示例仅提供名称服务，
无法单独满足这些要求。生产服务端、邀请管理工具和私有配置不包含在客户端分支中。
在已登录设备上设置登录密码后，另一台设备可用用户名和密码恢复账号。
服务器保存加密的账号备份，请使用独立的强密码。账号恢复不提供完整聊天历史备份。

从 Android 516 起，应用 ID 为 io.github.yujifei.lanqiao。旧包的数据不会自动迁移，
请先完成设备关联或账号恢复。更新同包应用时须保留原签名。
Windows 20261110.10 和 Android 518 将同一账号的多条个人会话按时间合并显示，
相同消息 ID 只显示一次。保留原会话和附件。两台设备需同时在线才能补齐离线消息，
Android 请保持应用在前台。两个客户端均已移除捐助入口。
Android 519 修复拨给自己时拨号页过早退出的问题，并在语音接通后保留通话控制按钮。
Windows 20261110.12 和 Android 520 在同一账号设备间同步昵称及头像，重连时核对名片的修改时间。
已下载的常见音视频附件可直接在蓝桥内播放。实际支持的编码取决于设备解码能力。
Windows 20261110.13 拨打同一账号时跳过本机，优先使用已连接的其他设备。语音和视频通话均适用。
Windows 20261110.14 和 Android 521 更新了聊天页的头像、气泡和时间分组。
新版单聊记录可按原始类型回拨，旧记录可选择语音或视频。两端均保护自己的联系人和会话。
Windows 20261110.15 和 Android 522 在“自己”会话里按发送设备排列消息。当前设备发送的消息显示在右侧，其他设备发送的消息显示在左侧。历史消息使用原始提交的设备信息，无需迁移。
Windows 20261110.20 和 Android 527 支持已启用成员在账户设置中生成一次性邀请码，需要支持 /invite 接口的私有目录。
Windows 使用上方工具栏和右下角发送按钮。按 Alt+S 发送，Shift+Enter 换行。点击剪刀后拖动框选，松开鼠标会把截图加入当前会话的待发送区。可点缩略图上的叉号移除，按 Esc 或右键取消框选。
Android 点击语音图标切换到按住说话，点击麦克风录音预览。轻点笑脸插入表情，长按发送默认表情。通过加号或长按发送按钮选择照片和文件。

本版本移除了独立 SIP 电话、协作文档及扩展插件。蓝桥账号间通话继续使用内部 SIP 信令。旧设备的协作文档需用原版本查看。

Windows 20261110.21 与 Android 528 需要在私有目录启用 /friends 接口，并在 /session 返回好友快照。
好友申请需由接收方确认。服务器按账号对保存状态及唯一会话编号，聊天内容仍由设备同步。双方需更新客户端。旧会话不自动授权。

Windows 20261110.22 收到新消息时会闪烁任务栏按钮。Android 529 支持通知栏和应用图标角标，请允许通知、桌面角标及后台运行。角标样式由桌面决定。
已静音的会话和正在查看的聊天不重复提醒。同一账号其他设备发到“自己”的消息也能提醒。

精简包保留中文与英文。Windows 打包时排除其他平台资源、开发工具和备用 Qt 样式。Android 手机包移除电视和车机入口，安装时会解压原生库，下载量减少但安装占用可能增加。使用 -PlanqiaoDirectLoad=true 构建可直接从 APK 加载原生库的版本，节省安装空间。

独立设备发现网络
----------------

部署 OpenDHT 时使用 dhtnode -s -p 4222 -n NETWORK_ID，移除公共 -b 参数。
NETWORK_ID 是与客户端 network_id 相同的 1 至 2147483647 之间的整数。
使用独立的节点状态文件，迁移时同步升级两端，配置私有 TURN 和用户名目录。
网络编号用于分隔路由，不能代替成员身份认证。知道编号且能连上服务的节点仍可加入。
两端保留局域网发现，禁用公共 DHT 代理列表。Windows 私有版禁用上游更新、
在线插件商店和词典下载。Android 使用 noPush 常驻服务。
私有版会覆盖旧账号的引导、代理和中转设置。请先备份账号。

Windows 打包
------------

以 -DBUILD_VERSION=20261110.22 配置 Windows 构建。在 lanqiao/windows/stage 中准备干净的发布目录，包含 LanQiao.exe、LanQiao.ico、
COPYING、Qt 运行库和资源文件。仅放入可分发的文件，安装程序会包含整个目录。
在 lanqiao/windows 下使用 Python 3.11 或更高版本运行 python manifest.py，
脚本将从 client-qt/extras/packaging/windows-ca 校验并复制 Mozilla 根证书和许可文本。
在干净的发布目录运行 python slim.py，生成 slim-stage、升级清单与精简版卸载清单。再运行 makensis installer.nsi。不要将私有安装包上传到代码托管平台。

安装后运行 LanQiao.exe --check-name-service 可只读测试默认用户名目录。
测试使用固定的虚拟用户名，不读取账号或提交注册。进程退出码 0 表示收到了
HTTP 200 或 404 响应。私有版还校验目录 JSON 结构。1 表示连接或服务异常，2 表示超时。
此修复不修改 Windows 系统信任库。发布新版时应复核 curl 发布的 Mozilla
证书包，同时更新客户端和 manifest.py 中的 SHA-256。


jami-project
============

This repository is the master repository for Jami. It contains a build script, build.py,
that can be used to build and install Jami from source on different platforms.

More documentation can be found on http://docs.jami.net. You may also build the documentation
with ``make docs``. The documentation will be built in ``docs/build/html``.

Using build.py
##############

Dependencies
------------

The Jami installer uses python3. Please make sure it is installed before running it.

Initialize the repositories
---------------------------

.. code-block:: bash

    ./build.py --init

It initializes and updates the submodules to set them at the top of their master branch. This
is ideal to have the latest development version.

However, in order to build a specific version of Jami, such as the Production one, please use

.. code-block:: bash

    git submodule update --init

On Linux
--------

1. Build and install all the dependencies:

.. code-block:: bash

    ./build.py --dependencies

Your distribution's package manager will be used. Adding the ``-y`` flag will install the 
dependencies non-interactively (assumes yes at all prompts).

2. Build and install locally under this repository:

.. code-block:: bash

    ./build.py --install

3. Run daemon and client that were installed locally:

.. code-block:: bash

	./build.py --run

You can then stop the processes with CTRL-C.

You can also run them in the background with the ``--background`` argument and then use the ``--stop`` command to stop them. Stdout and stderr go to daemon.log and client-gnome.log.

Install globally for all users instead
''''''''''''''''''''''''''''''''''''''

.. code-block:: bash

    ./build.py --install --global-install

Run global install:

.. code-block:: bash

    jami-gnome

This already starts the daemon automatically for us.

Uninstall the global install:

.. code-block:: bash

    ./build.py --uninstall

On OSX
------

You need to setup Homebrew (<http://brew.sh/>) since their is no built-in package manager on OSX.

Build and install all the dependencies:

.. code-block:: bash

    ./build.py --dependencies


Build and install locally under this repository:

.. code-block:: bash

    ./build.py --install

Output
''''''

You can find the .app file in the ``./install/client-macosx`` folder.

On Android
----------

Please make sure you have the Android SDK and NDK installed, and that their paths are properly set. For further information, please visit <https://git.jami.net/savoirfairelinux/jami-client-android>

Build and install locally under this repository:

.. code-block:: bash

    ./build.py --install --distribution=Android

Output
''''''

You can find the .apk file in the ./client-android/ring-android/app/build/outputs
