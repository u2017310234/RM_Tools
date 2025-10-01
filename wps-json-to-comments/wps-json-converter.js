/**
 * WPS JS - JSON文本转批注工具
 * 将JSON格式的文本数据转换为WPS文档中的批注
 * 作者：AI Assistant
 * 版本：1.0.0
 */

// 配置项
const CONFIG = {
    // 批注样式配置
    commentStyle: {
        backgroundColor: '#FFFF99',
        fontColor: '#000000',
        fontSize: 10
    },
    // JSON解析配置
    parseConfig: {
        maxDepth: 5,  // 最大嵌套深度
        arrayMaxItems: 10  // 数组最大显示项数
    }
};

/**
 * 主要功能类 - JSON转批注
 */
class JSONToCommentConverter {
    constructor() {
        this.app = Application;
        this.doc = this.app.ActiveDocument;
    }

    /**
     * 将JSON文本转换为批注
     * @param {string} jsonText - JSON格式的文本
     * @param {Object} options - 转换选项
     */
    convertJSONToComments(jsonText, options = {}) {
        try {
            // 解析JSON
            const jsonData = JSON.parse(jsonText);
            
            // 获取当前选中的文本范围
            const selection = this.app.Selection;
            if (selection.Type !== wdSelectionIP && selection.Type !== wdSelectionNormal) {
                throw new Error('请先选择要添加批注的文本位置');
            }

            // 创建批注内容
            const commentContent = this.formatJSONForComment(jsonData, options);
            
            // 添加批注
            this.addComment(selection.Range, commentContent);
            
            return {
                success: true,
                message: '成功将JSON转换为批注'
            };
            
        } catch (error) {
            return {
                success: false,
                message: `转换失败: ${error.message}`
            };
        }
    }

    /**
     * 格式化JSON数据为批注内容
     * @param {Object} jsonData - 解析后的JSON数据
     * @param {Object} options - 格式化选项
     * @returns {string} - 格式化后的批注内容
     */
    formatJSONForComment(jsonData, options = {}) {
        const indent = options.indent || 0;
        const maxDepth = options.maxDepth || CONFIG.parseConfig.maxDepth;
        
        if (indent > maxDepth) {
            return '[数据层级过深...]';
        }

        let result = '';
        const indentStr = '  '.repeat(indent);

        if (Array.isArray(jsonData)) {
            result += '[\n';
            const maxItems = Math.min(jsonData.length, CONFIG.parseConfig.arrayMaxItems);
            
            for (let i = 0; i < maxItems; i++) {
                result += indentStr + '  ';
                result += this.formatValue(jsonData[i], { ...options, indent: indent + 1 });
                if (i < maxItems - 1) result += ',';
                result += '\n';
            }
            
            if (jsonData.length > maxItems) {
                result += indentStr + `  ... (还有${jsonData.length - maxItems}项)\n`;
            }
            
            result += indentStr + ']';
            
        } else if (typeof jsonData === 'object' && jsonData !== null) {
            result += '{\n';
            const keys = Object.keys(jsonData);
            
            keys.forEach((key, index) => {
                result += indentStr + `  "${key}": `;
                result += this.formatValue(jsonData[key], { ...options, indent: indent + 1 });
                if (index < keys.length - 1) result += ',';
                result += '\n';
            });
            
            result += indentStr + '}';
            
        } else {
            result = this.formatValue(jsonData, options);
        }

        return result;
    }

    /**
     * 格式化单个值
     * @param {*} value - 要格式化的值
     * @param {Object} options - 格式化选项
     * @returns {string} - 格式化后的值
     */
    formatValue(value, options = {}) {
        if (value === null) return 'null';
        if (value === undefined) return 'undefined';
        
        if (typeof value === 'string') {
            return `"${value}"`;
        } else if (typeof value === 'number' || typeof value === 'boolean') {
            return String(value);
        } else if (Array.isArray(value) || typeof value === 'object') {
            return this.formatJSONForComment(value, options);
        }
        
        return String(value);
    }

    /**
     * 添加批注到指定范围
     * @param {Range} range - 文档范围
     * @param {string} content - 批注内容
     */
    addComment(range, content) {
        try {
            // 添加批注
            const comment = this.doc.Comments.Add(range, content);
            
            // 设置批注样式
            if (comment && comment.Range) {
                const commentRange = comment.Range;
                commentRange.Font.Size = CONFIG.commentStyle.fontSize;
                commentRange.Font.Color = this.convertColorToWPSColor(CONFIG.commentStyle.fontColor);
            }
            
            return comment;
            
        } catch (error) {
            throw new Error(`添加批注失败: ${error.message}`);
        }
    }

    /**
     * 转换颜色格式为WPS兼容格式
     * @param {string} hexColor - 十六进制颜色值
     * @returns {number} - WPS颜色值
     */
    convertColorToWPSColor(hexColor) {
        // 移除#号
        hexColor = hexColor.replace('#', '');
        
        // 转换为RGB
        const r = parseInt(hexColor.substr(0, 2), 16);
        const g = parseInt(hexColor.substr(2, 2), 16);
        const b = parseInt(hexColor.substr(4, 2), 16);
        
        // WPS颜色格式: RGB转换为BGR格式的数值
        return r + (g * 256) + (b * 65536);
    }

    /**
     * 批量处理多个JSON文本
     * @param {Array} jsonTexts - JSON文本数组
     * @param {Object} options - 处理选项
     */
    batchConvertJSONToComments(jsonTexts, options = {}) {
        const results = [];
        
        jsonTexts.forEach((jsonText, index) => {
            try {
                const result = this.convertJSONToComments(jsonText, {
                    ...options,
                    prefix: `[${index + 1}] `
                });
                results.push(result);
            } catch (error) {
                results.push({
                    success: false,
                    message: `第${index + 1}个JSON转换失败: ${error.message}`
                });
            }
        });
        
        return results;
    }

    /**
     * 从选中文本中提取JSON并转换为批注
     */
    convertSelectedTextToComment() {
        try {
            const selection = this.app.Selection;
            if (selection.Type === wdSelectionIP) {
                throw new Error('请先选择包含JSON的文本');
            }
            
            const selectedText = selection.Text;
            return this.convertJSONToComments(selectedText);
            
        } catch (error) {
            return {
                success: false,
                message: error.message
            };
        }
    }
}

/**
 * 工具函数集合
 */
const JSONCommentUtils = {
    /**
     * 验证JSON格式
     * @param {string} jsonText - JSON文本
     * @returns {Object} - 验证结果
     */
    validateJSON: function(jsonText) {
        try {
            JSON.parse(jsonText);
            return { valid: true, message: 'JSON格式正确' };
        } catch (error) {
            return { valid: false, message: `JSON格式错误: ${error.message}` };
        }
    },

    /**
     * 美化JSON格式
     * @param {string} jsonText - JSON文本
     * @param {number} spaces - 缩进空格数
     * @returns {string} - 美化后的JSON
     */
    beautifyJSON: function(jsonText, spaces = 2) {
        try {
            const parsed = JSON.parse(jsonText);
            return JSON.stringify(parsed, null, spaces);
        } catch (error) {
            throw new Error(`JSON美化失败: ${error.message}`);
        }
    },

    /**
     * 压缩JSON格式
     * @param {string} jsonText - JSON文本
     * @returns {string} - 压缩后的JSON
     */
    minifyJSON: function(jsonText) {
        try {
            const parsed = JSON.parse(jsonText);
            return JSON.stringify(parsed);
        } catch (error) {
            throw new Error(`JSON压缩失败: ${error.message}`);
        }
    }
};

/**
 * 主要API接口
 */
const WPSJSONCommentAPI = {
    // 创建转换器实例
    createConverter: function() {
        return new JSONToCommentConverter();
    },

    // 快速转换选中的JSON文本为批注
    quickConvert: function() {
        const converter = new JSONToCommentConverter();
        return converter.convertSelectedTextToComment();
    },

    // 显示操作结果
    showResult: function(result) {
        if (result.success) {
            alert('✓ ' + result.message);
        } else {
            alert('✗ ' + result.message);
        }
    },

    // 工具函数
    utils: JSONCommentUtils
};

/**
 * 使用示例和快捷命令
 */
function example_usage() {
    // 示例1: 转换选中的JSON文本
    const result1 = WPSJSONCommentAPI.quickConvert();
    WPSJSONCommentAPI.showResult(result1);

    // 示例2: 手动指定JSON文本
    const converter = WPSJSONCommentAPI.createConverter();
    const jsonText = '{"name": "张三", "age": 30, "skills": ["JavaScript", "Python"]}';
    const result2 = converter.convertJSONToComments(jsonText);
    WPSJSONCommentAPI.showResult(result2);

    // 示例3: 验证JSON格式
    const validation = WPSJSONCommentAPI.utils.validateJSON(jsonText);
    console.log(validation);
}

// 导出主要API
if (typeof module !== 'undefined' && module.exports) {
    module.exports = WPSJSONCommentAPI;
}

// 全局可用
if (typeof window !== 'undefined') {
    window.WPSJSONCommentAPI = WPSJSONCommentAPI;
}
