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


Windows 打包
------------

在 lanqiao/windows/stage 中准备干净的发布目录，包含 Jami.exe、jami.ico、
COPYING、Qt 运行库和资源文件。仅放入可分发的文件，安装程序会包含整个目录。
在 lanqiao/windows 下使用 Python 3.11 或更高版本运行 python manifest.py，
再运行 makensis installer.nsi。不要将私有安装包上传到代码托管平台。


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
