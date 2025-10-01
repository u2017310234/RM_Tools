/**
 * WPS Advanced Toolkit - 高级WPS Office JavaScript工具包
 * 提供全面的WPS文档、表格、演示文稿操作功能
 * 作者：AI Assistant
 * 版本：2.0.0
 */

// ==================== 核心配置 ====================

const WPS_CONFIG = {
    // 文档样式配置
    styles: {
        heading1: { fontSize: 18, bold: true, color: '#000080' },
        heading2: { fontSize: 16, bold: true, color: '#0066CC' },
        heading3: { fontSize: 14, bold: true, color: '#4CAF50' },
        normal: { fontSize: 12, bold: false, color: '#000000' },
        highlight: { backgroundColor: '#FFFF99', color: '#000000' },
        warning: { backgroundColor: '#FFE5E5', color: '#CC0000' },
        success: { backgroundColor: '#E5F5E5', color: '#006600' }
    },
    // 表格样式配置
    tableStyles: {
        header: { fontSize: 11, bold: true, backgroundColor: '#4CAF50', color: '#FFFFFF' },
        row: { fontSize: 10, backgroundColor: '#F9F9F9' },
        alternateRow: { fontSize: 10, backgroundColor: '#FFFFFF' }
    },
    // 批注配置
    comments: {
        defaultStyle: { backgroundColor: '#FFFF99', fontSize: 10 },
        colors: {
            info: '#E3F2FD',
            warning: '#FFF3E0', 
            error: '#FFEBEE',
            success: '#E8F5E8'
        }
    }
};

// ==================== 文档操作类 ====================

/**
 * WPS Writer 文档操作类
 */
class WPSDocumentManager {
    constructor() {
        this.app = Application;
        this.doc = this.app.ActiveDocument;
        this.selection = this.app.Selection;
    }

    /**
     * 创建新文档
     * @param {string} template - 模板路径（可选）
     */
    createDocument(template = null) {
        try {
            if (template) {
                return this.app.Documents.Add(template);
            } else {
                return this.app.Documents.Add();
            }
        } catch (error) {
            throw new Error(`创建文档失败: ${error.message}`);
        }
    }

    /**
     * 插入格式化文本
     * @param {string} text - 要插入的文本
     * @param {Object} style - 样式配置
     */
    insertFormattedText(text, style = {}) {
        try {
            this.selection.TypeText(text);
            
            // 选中刚插入的文本
            this.selection.MoveLeft(wdCharacter, text.length, wdExtend);
            
            // 应用样式
            this.applyTextStyle(this.selection.Range, style);
            
            // 移动到文本末尾
            this.selection.Collapse(wdCollapseEnd);
            
            return true;
        } catch (error) {
            throw new Error(`插入文本失败: ${error.message}`);
        }
    }

    /**
     * 应用文本样式
     * @param {Range} range - 文本范围
     * @param {Object} style - 样式配置
     */
    applyTextStyle(range, style) {
        if (style.fontSize) range.Font.Size = style.fontSize;
        if (style.bold) range.Font.Bold = style.bold;
        if (style.italic) range.Font.Italic = style.italic;
        if (style.underline) range.Font.Underline = wdUnderlineSingle;
        if (style.color) range.Font.Color = this.hexToWPSColor(style.color);
        if (style.backgroundColor) {
            range.HighlightColorIndex = this.getHighlightColor(style.backgroundColor);
        }
    }

    /**
     * 插入标题
     * @param {string} text - 标题文本
     * @param {number} level - 标题级别 (1-3)
     */
    insertHeading(text, level = 1) {
        const styles = {
