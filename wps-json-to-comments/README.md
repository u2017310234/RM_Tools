# WPS JSON转批注工具

一个强大的WPS Office JavaScript工具，用于将JSON格式的文本数据转换为文档中的批注。

## 🎯 功能概述

这个工具可以帮助您：
- 将复杂的JSON数据结构转换为易读的WPS文档批注
- 自动格式化JSON内容，提高可读性
- 批量处理多个JSON文本
- 验证JSON格式的正确性
- 自定义批注样式和显示选项

## 📦 文件说明

```
wps-json-to-comments/
├── wps-json-converter.js    # 核心JavaScript脚本
├── example.html            # 详细使用示例和说明
├── README.md               # 项目说明文档
└── sample-data.json        # 示例JSON数据
```

## 🚀 快速开始

### 1. 安装和配置

1. 打开WPS Writer文档
2. 按 `Alt + F11` 打开VBA编辑器
3. 插入 → 模块，创建新模块
4. 将 `wps-json-converter.js` 中的代码复制到模块中
5. 保存并关闭VBA编辑器

### 2. 基本使用

```javascript
// 快速转换选中的JSON文本
const result = WPSJSONCommentAPI.quickConvert();
WPSJSONCommentAPI.showResult(result);
```

### 3. 高级使用

```javascript
// 创建转换器实例
const converter = WPSJSONCommentAPI.createConverter();

// 自定义JSON文本
const jsonText = `{
  "用户": {
    "姓名": "张三",
    "年龄": 30,
    "技能": ["JavaScript", "Python", "Java"]
  }
}`;

// 执行转换
const result = converter.convertJSONToComments(jsonText);
WPSJSONCommentAPI.showResult(result);
```

## 🔧 API参考

### 主要类和方法

#### WPSJSONCommentAPI

主要的API接口对象。

**方法：**

- `createConverter()` - 创建转换器实例
- `quickConvert()` - 快速转换选中文本
- `showResult(result)` - 显示操作结果
- `utils` - 工具函数集合

#### JSONToCommentConverter

核心转换器类。

**主要方法：**

```javascript
// 转换JSON文本为批注
convertJSONToComments(jsonText, options)

// 批量转换多个JSON
batchConvertJSONToComments(jsonTexts, options)

// 转换选中文本
convertSelectedTextToComment()
```

#### 工具函数 (utils)

```javascript
// 验证JSON格式
WPSJSONCommentAPI.utils.validateJSON(jsonText)

// 美化JSON格式
WPSJSONCommentAPI.utils.beautifyJSON(jsonText, spaces)

// 压缩JSON格式
WPSJSONCommentAPI.utils.minifyJSON(jsonText)
```

## ⚙️ 配置选项

### 全局配置

```javascript
const CONFIG = {
    // 批注样式配置
    commentStyle: {
        backgroundColor: '#FFFF99',  // 批注背景色
        fontColor: '#000000',        // 字体颜色
        fontSize: 10                 // 字体大小
    },
    // JSON解析配置
    parseConfig: {
        maxDepth: 5,      // 最大嵌套深度
        arrayMaxItems: 10 // 数组最大显示项数
    }
};
```

### 转换选项

```javascript
const options = {
    maxDepth: 3,        // 覆盖全局最大深度设置
    arrayMaxItems: 5,   // 覆盖全局数组项数限制
    indent: 0,          // 起始缩进级别
    prefix: ''          // 批注内容前缀
};
```

## 📝 使用场景

### 1. API文档编写
在技术文档中添加API响应示例的详细批注。

```javascript
const apiResponse = `{
  "status": "success",
  "data": {
    "users": [
      {"id": 1, "name": "张三"},
      {"id": 2, "name": "李四"}
    ]
  }
}`;

const converter = WPSJSONCommentAPI.createConverter();
converter.convertJSONToComments(apiResponse);
```

### 2. 配置文件说明
为复杂的配置文件添加说明批注。

```javascript
const configData = `{
  "database": {
    "host": "localhost",
    "port": 3306,
    "username": "admin"
  },
  "cache": {
    "enabled": true,
    "ttl": 3600
  }
}`;

// 添加为批注进行说明
```

### 3. 数据结构文档化
在设计文档中说明数据结构。

```javascript
const dataStructure = `{
  "订单": {
    "订单ID": "string",
    "客户信息": {
      "姓名": "string",
      "电话": "string"
    },
    "商品列表": [
      {
        "商品名": "string",
        "数量": "number",
        "价格": "number"
      }
    ]
  }
}`;
```

## 🔍 错误处理

工具提供了完善的错误处理机制：

```javascript
const result = converter.convertJSONToComments(invalidJSON);
if (!result.success) {
    console.error('转换失败:', result.message);
    // 处理错误情况
}
```

## 🐛 常见问题

### Q: 提示"请先选择要添加批注的文本位置"？
**A:** 确保在WPS文档中选中了文本或将光标放在要添加批注的位置。

### Q: JSON格式验证失败？
**A:** 使用工具提供的验证功能：
```javascript
const validation = WPSJSONCommentAPI.utils.validateJSON(jsonText);
if (!validation.valid) {
    console.log('错误:', validation.message);
}
```

### Q: 批注样式不生效？
**A:** 检查WPS版本兼容性，确保使用的是较新版本的WPS Office。

### Q: 脚本执行失败？
**A:** 确保：
- WPS宏功能已启用
- 安全设置允许运行宏
- 文档处于可编辑状态

## 🔄 版本历史

### v1.0.0 (当前版本)
- ✅ 基本JSON转批注功能
- ✅ 批量处理支持
- ✅ JSON格式验证
- ✅ 自定义样式配置
- ✅ 完整的错误处理
- ✅ 工具函数集合

## 🤝 贡献

欢迎提交问题报告和功能建议！

## 📄 许可证

本项目采用 MIT 许可证。

## 🏷️ 标签

`WPS Office` `JavaScript` `JSON` `批注` `文档工具` `自动化`

---

**注意：** 本工具需要在WPS Office环境中运行，不支持其他办公软件。使用前请确保WPS版本支持JavaScript宏功能。
