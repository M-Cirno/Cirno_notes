---
title: "阿里云OSS"
date: 2026-12-01
categories:
  - "课程资料"
  - "Java后端开发-轻客管家"
tags:
  - "Java"
  - "认证"
  - "SpringBoot"
---

# 阿里云OSS

阿里云是阿里巴巴集团旗下全球领先的云计算公司，也是国内最大的云服务提供商 。

![image.png](图片/ch11-阿里云OSS/image%2014.png)

**云服务**指的就是通过互联网对外提供的各种各样的服务，比如像：语音服务、短信服务、邮件服务、视频直播服务、文字识别服务、对象存储服务等等。

当我们在项目开发时需要用到某个或某些服务，就不需要自己来开发了，可以直接使用阿里云提供好的这些现成服务就可以了。比如：在项目开发当中，我们要实现一个短信发送的功能，如果我们项目组自己实现，将会非常繁琐，因为你需要和各个运营商进行对接。而此时阿里云完成了和三大运营商对接，并对外提供了一个短信服务。我们项目组只需要调用阿里云提供的短信服务，就可以很方便的来发送短信了。这样就降低了我们项目的开发难度，同时也提高了项目的开发效率。（大白话：别人帮我们实现好了功能，我们只要调用即可）

云服务提供商给我们提供的软件服务通常是需要收取一部分费用的。

阿里云对象存储OSS（Object Storage Service），是一款海量、安全、低成本、高可靠的云存储服务。使用OSS，您可以通过网络随时存储和调用包括文本、图片、音频和视频等在内的各种文件。

![image.png](图片/ch11-阿里云OSS/image%2020.png)

在我们使用了阿里云OSS对象存储服务之后，我们的项目当中如果涉及到文件上传这样的业务，在前端进行文件上传并请求到服务端时，在服务器本地磁盘当中就不需要再来存储文件了。我们直接将接收到的文件上传到oss，由 oss帮我们存储和管理，同时阿里云的oss存储服务还保障了我们所存储内容的安全可靠。

![image.png](图片/ch11-阿里云OSS/image%206.png)

那我们学习使用这类云服务，我们主要学习什么呢？其实我们主要学习的是如何在项目当中来使用云服务完成具体的业务功能。而无论使用什么样的云服务，阿里云也好，腾讯云、华为云也罢，在使用第三方的服务时，操作的思路都是一样的。

![image.png](图片/ch11-阿里云OSS/image%2013.png)

**SDK：**Software Development Kit 的缩写，软件开发工具包，包括辅助软件开发的依赖（jar包）、代码示例等，都可以叫做SDK。

简单说，sdk中包含了我们使用第三方云服务时所需要的依赖，以及一些示例代码。我们可以参照sdk所提供的示例代码就可以完成入门程序。

## 准备

第三方服务使用的通用思路，我们做一个简单介绍之后，接下来我们就来介绍一下我们当前要使用的阿里云oss对象存储服务具体的使用步骤。

![image.png](图片/ch11-阿里云OSS/image%203.png)

**Bucket：**存储空间是用户用于存储对象（Object，就是文件）的容器，所有的对象都必须隶属于某个存储空间。

### 账号准备

下面我们根据之前介绍的使用步骤，完成准备工作：

**1\)\. 注册阿里云账户（注册完成后需要实名认证）**

https://account\.aliyun\.com/login/login\.htm?oauth_callback=https%3A%2F%2Fwww\.aliyun\.com%2F

![image.png](图片/ch11-阿里云OSS/image%204.png)

**2\)\. 注册完账号之后，就可以登录阿里云**

![image.png](图片/ch11-阿里云OSS/image%2019.png)

### 开通OSS云服务

**1\)\. 通过控制台找到对象存储OSS服务**

![image.png](图片/ch11-阿里云OSS/image%2017.png)

选择要开通的服务

![image.png](图片/ch11-阿里云OSS/image%2021.png)

如果是第一次访问，还需要开通对象存储服务OSS

![image.png](图片/ch11-阿里云OSS/image%208.png)

**2\)\. 开通OSS服务之后，就可以进入到阿里云对象存储的控制台**

![image.png](图片/ch11-阿里云OSS/image%2016.png)

**3\)\. 点击左侧的 "Bucket列表"，创建一个Bucket**

![image.png](图片/ch11-阿里云OSS/image%2015.png)

输入Bucket的相关信息\.

![image.png](图片/ch11-阿里云OSS/image%209.png)

其他的信息，配置项使用默认的即可。

**4\)\. 设置 Bucket 公共读权限**

点击关闭 "阻止公共访问" 按钮。

![image.png](图片/ch11-阿里云OSS/image%205.png)

![image.png](图片/ch11-阿里云OSS/image%2023.png)

设置读写权限为公共读。

![image.png](图片/ch11-阿里云OSS/image%2012.png)

最终形式如下：

![image.png](图片/ch11-阿里云OSS/image%2010.png)

### 配置AccessKey

**1\)\. 创建AccessKey**

点击 "AccessKey管理"，进入到管理页面。

![image.png](图片/ch11-阿里云OSS/image%2011.png)

点击 "创建AccessKey"。

![image.png](图片/ch11-阿里云OSS/image%201.png)

![image.png](图片/ch11-阿里云OSS/image%2022.png)

**2\)\. 配置AccessKey**

以**管理员身份**打开CMD命令行，执行如下命令，配置系统的环境变量。

```Bash
set OSS_ACCESS_KEY_ID=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
set OSS_ACCESS_KEY_SECRET=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

**注意：将上述的ACCESS_KEY_ID  与 ACCESS_KEY_SECRET 的值一定一定一定一定一定一定要替换成自己的！！！！！！**

执行如下命令，让更改生效。

```Bash
setx OSS_ACCESS_KEY_ID "%OSS_ACCESS_KEY_ID%"
setx OSS_ACCESS_KEY_SECRET "%OSS_ACCESS_KEY_SECRET%"
```

执行如下命令，验证环境变量是否生效。

```Bash
echo %OSS_ACCESS_KEY_ID%
echo %OSS_ACCESS_KEY_SECRET%
```

**注意：**如果配置好了AccessKeyId，AccessKeySecret之后，记得将IDEA关闭掉，然后重新打开。

**注意：**如果配置好了AccessKeyId，AccessKeySecret之后，记得将IDEA关闭掉，然后重新打开。

**注意：**如果配置好了AccessKeyId，AccessKeySecret之后，记得将IDEA关闭掉，然后重新打开。

## 入门

阿里云oss 对象存储服务的准备工作我们已经完成了，接下来我们就来完成第二步操作：参照官方所提供的sdk示例来编写入门程序。

首先我们需要来打开阿里云OSS的官方文档，在官方文档中找到 SDK 的示例代码：

![image.png](图片/ch11-阿里云OSS/image%2018.png)

![image.png](图片/ch11-阿里云OSS/image.png)

如果是在实际开发当中，我们是需要从前往后仔细的去阅读这一份文档的，但是由于现在是教学，我们就只挑重点的去看。有兴趣的同学大家下来也可以自己去看一下这份官方文档。

参照文档，引入依赖：

![image.png](图片/ch11-阿里云OSS/image%207.png)

```XML
<!--阿里云OSS依赖-->
<dependency>
    <groupId>com.aliyun.oss</groupId>
    <artifactId>aliyun-sdk-oss</artifactId>
    <version>3.17.4</version>
</dependency>

<dependency>
    <groupId>javax.xml.bind</groupId>
    <artifactId>jaxb-api</artifactId>
    <version>2.3.1</version>
</dependency>
<dependency>
    <groupId>javax.activation</groupId>
    <artifactId>activation</artifactId>
    <version>1.1.1</version>
</dependency>
<!-- no more than 2.3.3-->
<dependency>
    <groupId>org.glassfish.jaxb</groupId>
    <artifactId>jaxb-runtime</artifactId>
    <version>2.3.3</version>
</dependency>
```

参照文档，编写入门程序：

![image.png](图片/ch11-阿里云OSS/image%202.png)

将官方提供的入门程序，复制过来，将里面的参数值改造成我们自己的即可。代码如下：

```Java
package com.qk;

import com.aliyun.oss.*;
import com.aliyun.oss.common.auth.*;
import com.aliyun.oss.common.comm.SignVersion;
import com.aliyun.oss.model.*;
import java.io.ByteArrayInputStream;
import java.nio.file.Files;
import java.nio.file.Paths;

public class Demo {

    public static void main(String[] args) throws Exception {
         // Endpoint以华东1（杭州）为例，其它Region请按实际情况填写。
        String endpoint = "https://oss-cn-beijing.aliyuncs.com";
         // 从环境变量中获取访问凭证。运行本代码示例之前，请确保已设置环境变量OSS_ACCESS_KEY_ID和OSS_ACCESS_KEY_SECRET。
        EnvironmentVariableCredentialsProvider credentialsProvider = CredentialsProviderFactory.newEnvironmentVariableCredentialsProvider();
         // 填写Bucket名称，例如examplebucket。
        String bucketName = "ai-web-2025";
         // 填写Object完整路径，完整路径中不能包含Bucket名称，例如exampledir/exampleobject.txt。
        String objectName = "001.jpg";
         // 填写Bucket所在地域。以华东1（杭州）为例，Region填写为cn-hangzhou。
        String region = "cn-beijing";

         // 创建OSSClient实例。
        // 当OSSClient实例不再使用时，调用shutdown方法以释放资源。
        ClientBuilderConfiguration clientBuilderConfiguration = new ClientBuilderConfiguration();
        clientBuilderConfiguration.setSignatureVersion(SignVersion.V4);
        OSS ossClient = OSSClientBuilder.create()
                        .endpoint(endpoint)
                        .credentialsProvider(credentialsProvider)
                        .clientConfiguration(clientBuilderConfiguration)
                        .region(region)
                        .build();

        try {
             // 填写Byte数组。
            byte[] content = Files.readAllBytes(Paths.get("C:\\Users\\Lenovo\\Pictures\\33.jpeg"));
             // 创建PutObjectRequest对象。
            PutObjectRequest putObjectRequest = new PutObjectRequest(bucketName, objectName, new ByteArrayInputStream(content));

             // 创建PutObject请求。
            PutObjectResult result = ossClient.putObject(putObjectRequest);
        } catch (OSSException oe) {
            System.out.println("Caught an OSSException, which means your request made it to OSS, but was rejected with an error response for some reason.");
            System.out.println("Error Message:" + oe.getErrorMessage());
            System.out.println("Error Code:" + oe.getErrorCode());
            System.out.println("Request ID:" + oe.getRequestId());
            System.out.println("Host ID:" + oe.getHostId());
        } catch (ClientException ce) {
            System.out.println("Caught an ClientException, which means the client encountered a serious internal problem while trying to communicate with OSS, such as not being able to access the network.");
            System.out.println("Error Message:" + ce.getMessage());
        } finally {
            if (ossClient != null) {
                ossClient.shutdown();
            }
        }
    }
}
```

切记，大家需要将上面的 `endpoint` ，`bucketName`，`objectName`，`file` 都需要改成自己的。

在以上代码中，需要替换的内容为：

- endpoint：阿里云OSS中的bucket对应的域名

- bucketName：Bucket名称

- objectName：对象名称，在Bucket中存储的对象的名称

- region：bucket所属区域

运行以上程序后，会把本地的文件上传到阿里云OSS服务器上。
