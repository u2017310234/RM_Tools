// AI分析结果批注系统 - 主要JavaScript功能
class AnnotationSystem {
    constructor() {
        this.isAnnotationsVisible = true;
        this.currentFilter = 'all';
        this.activeAnnotation = null;
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.setupInteractivity();
        console.log('AI分析结果批注系统初始化完成');
    }

    setupEventListeners() {
        // 切换批注显示/隐藏
        const toggleBtn = document.getElementById('toggleAnnotations');
        if (toggleBtn) {
            // 移除之前的事件监听器
            toggleBtn.replaceWith(toggleBtn.cloneNode(true));
            document.getElementById('toggleAnnotations').addEventListener('click', () => this.toggleAnnotations());
        }

        // 批注类型过滤
        const filterSelect = document.getElementById('filterType');
        if (filterSelect) {
            filterSelect.replaceWith(filterSelect.cloneNode(true));
            document.getElementById('filterType').addEventListener('change', (e) => this.filterAnnotations(e.target.value));
        }

        // 为所有高亮文本添加事件监听器（包括动态生成的）
        const highlightedElements = document.querySelectorAll('.highlighted');
        highlightedElements.forEach(element => {
            // 创建新的克隆元素来移除旧的事件监听器
            const newElement = element.cloneNode(true);
            element.parentNode.replaceChild(newElement, element);
            
            // 为新元素添加事件监听器
            newElement.addEventListener('click', (e) => this.handleHighlightClick(e));
            newElement.addEventListener('mouseenter', (e) => this.handleHighlightHover(e, true));
            newElement.addEventListener('mouseleave', (e) => this.handleHighlightHover(e, false));
        });

        // 为所有批注卡片添加事件监听器（包括动态生成的）
        const annotationCards = document.querySelectorAll('.annotation-card');
        annotationCards.forEach(card => {
            // 创建新的克隆元素来移除旧的事件监听器
            const newCard = card.cloneNode(true);
            card.parentNode.replaceChild(newCard, card);
            
            // 为新卡片添加事件监听器
            newCard.addEventListener('click', (e) => this.handleAnnotationClick(e));
            newCard.addEventListener('mouseenter', (e) => this.handleAnnotationHover(e, true));
            newCard.addEventListener('mouseleave', (e) => this.handleAnnotationHover(e, false));
        });

        // 复制按钮事件
        const copyButtons = document.querySelectorAll('.copy-btn');
        copyButtons.forEach(btn => {
            const newBtn = btn.cloneNode(true);
            btn.parentNode.replaceChild(newBtn, btn);
            newBtn.addEventListener('click', (e) => this.handleCopyAnnotation(e));
        });
    }

    setupInteractivity() {
        // 初始状态设置
        this.updateToggleButtonText();
        this.filterAnnotations(this.currentFilter);
    }

    // 重新初始化交互功能（用于动态内容更新后）
    reinitialize() {
        // 清除当前激活状态
        this.activeAnnotation = null;
        this.clearActiveStates();
        
        // 重新设置事件监听器和交互功能
        this.setupEventListeners();
        this.setupInteractivity();
        
        // 調試信息：檢查高亮元素和批註卡片
        const highlightedElements = document.querySelectorAll('.highlighted');
        const annotationCards = document.querySelectorAll('.annotation-card');
        
        console.log(`重新初始化完成：找到 ${highlightedElements.length} 個高亮元素，${annotationCards.length} 個批註卡片`);
        
        // 檢查每個高亮元素的 data-annotation 屬性
        highlightedElements.forEach((el, index) => {
            const annotationId = el.getAttribute('data-annotation');
            console.log(`高亮元素 ${index + 1}: data-annotation="${annotationId}", 文本="${el.textContent.trim()}"`);
        });
    }

    // 切换批注显示/隐藏
    toggleAnnotations() {
        this.isAnnotationsVisible = !this.isAnnotationsVisible;
        const container = document.querySelector('.container');
        
        if (this.isAnnotationsVisible) {
            container.classList.remove('annotations-hidden');
        } else {
            container.classList.add('annotations-hidden');
            this.clearActiveStates();
        }
        
        this.updateToggleButtonText();
    }

    updateToggleButtonText() {
        const toggleBtn = document.getElementById('toggleAnnotations');
        if (toggleBtn) {
            toggleBtn.textContent = this.isAnnotationsVisible ? '隐藏批注' : '显示批注';
        }
    }

    // 过滤批注类型
    filterAnnotations(filterType) {
        this.currentFilter = filterType;
        const annotationCards = document.querySelectorAll('.annotation-card');
        
        annotationCards.forEach(card => {
            const cardType = card.getAttribute('data-type');
            
            if (filterType === 'all' || cardType === filterType) {
                card.classList.remove('filtered');
                card.style.display = 'block';
            } else {
                card.classList.add('filtered');
                card.style.display = 'none';
            }
        });

        // 同时更新对应的高亮文本
        this.updateHighlightVisibility();
    }

    updateHighlightVisibility() {
        const highlightedElements = document.querySelectorAll('.highlighted');
        
        highlightedElements.forEach(element => {
            const annotationId = element.getAttribute('data-annotation');
            const correspondingCard = document.querySelector(`.annotation-card[data-id="${annotationId}"]`);
            
            if (correspondingCard && correspondingCard.classList.contains('filtered')) {
                element.style.opacity = '0.3';
                element.style.pointerEvents = 'none';
            } else {
                element.style.opacity = '1';
                element.style.pointerEvents = 'auto';
            }
        });
    }

    // 处理高亮文本点击
    handleHighlightClick(event) {
        if (!this.isAnnotationsVisible) return;
        
        const annotationId = event.target.getAttribute('data-annotation');
        this.activateAnnotationPair(annotationId);
        this.scrollToAnnotation(annotationId);
    }

    // 处理高亮文本悬停
    handleHighlightHover(event, isEntering) {
        if (!this.isAnnotationsVisible) return;
        
        const annotationId = event.target.getAttribute('data-annotation');
        const correspondingCard = document.querySelector(`.annotation-card[data-id="${annotationId}"]`);
        
        if (correspondingCard && !correspondingCard.classList.contains('filtered')) {
            if (isEntering) {
                correspondingCard.classList.add('highlighted');
                this.createConnectionLine(event.target, correspondingCard);
            } else {
                correspondingCard.classList.remove('highlighted');
                this.removeConnectionLine();
            }
        }
    }

    // 处理批注卡片点击
    handleAnnotationClick(event) {
        // 避免复制按钮触发
        if (event.target.classList.contains('copy-btn')) return;
        
        const annotationId = event.currentTarget.getAttribute('data-id');
        this.activateAnnotationPair(annotationId);
        this.scrollToHighlight(annotationId);
    }

    // 处理批注卡片悬停
    handleAnnotationHover(event, isEntering) {
        if (!this.isAnnotationsVisible) return;
        
        const annotationId = event.currentTarget.getAttribute('data-id');
        const correspondingHighlight = document.querySelector(`.highlighted[data-annotation="${annotationId}"]`);
        
        if (correspondingHighlight) {
            if (isEntering) {
                correspondingHighlight.classList.add('active');
                this.createConnectionLine(correspondingHighlight, event.currentTarget);
            } else {
                correspondingHighlight.classList.remove('active');
                this.removeConnectionLine();
            }
        }
    }

    // 激活对应的批注对
    activateAnnotationPair(annotationId) {
        // 清除之前的激活状态
        this.clearActiveStates();
        
        // 激活当前选中的元素
        const highlightElement = document.querySelector(`.highlighted[data-annotation="${annotationId}"]`);
        const annotationCard = document.querySelector(`.annotation-card[data-id="${annotationId}"]`);
        
        if (highlightElement) {
            highlightElement.classList.add('active');
        }
        
        if (annotationCard) {
            annotationCard.classList.add('highlighted');
        }
        
        this.activeAnnotation = annotationId;
    }

    // 清除所有激活状态
    clearActiveStates() {
        const activeHighlights = document.querySelectorAll('.highlighted.active');
        const activeCards = document.querySelectorAll('.annotation-card.highlighted');
        
        activeHighlights.forEach(el => el.classList.remove('active'));
        activeCards.forEach(el => el.classList.remove('highlighted'));
        
        this.removeConnectionLine();
        this.activeAnnotation = null;
    }

    // 滚动到指定批注
    scrollToAnnotation(annotationId) {
        const annotationCard = document.querySelector(`.annotation-card[data-id="${annotationId}"]`);
        if (annotationCard && !annotationCard.classList.contains('filtered')) {
            annotationCard.scrollIntoView({
                behavior: 'smooth',
                block: 'center'
            });
        }
    }

    // 滚动到指定高亮文本
    scrollToHighlight(annotationId) {
        const highlightElement = document.querySelector(`.highlighted[data-annotation="${annotationId}"]`);
        if (highlightElement) {
            highlightElement.scrollIntoView({
                behavior: 'smooth',
                block: 'center'
            });
        }
    }

    // 创建连接线（可选功能）
    createConnectionLine(sourceElement, targetElement) {
        this.removeConnectionLine(); // 先移除existing line
        
        const sourceRect = sourceElement.getBoundingClientRect();
        const targetRect = targetElement.getBoundingClientRect();
        
        // 简单的连接线实现
        const line = document.createElement('div');
        line.className = 'connection-line';
        line.id = 'active-connection-line';
        
        // 计算连接线位置（简化版本）
        const startY = sourceRect.top + sourceRect.height / 2;
        const endY = targetRect.top + targetRect.height / 2;
        const startX = sourceRect.right;
        const endX = targetRect.left;
        
        // 设置连接线样式
        line.style.position = 'fixed';
        line.style.left = `${startX}px`;
        line.style.top = `${Math.min(startY, endY)}px`;
        line.style.width = `${Math.abs(endX - startX)}px`;
        line.style.height = '0px';
        line.style.borderTop = '2px dashed #3498db';
        line.style.opacity = '0.6';
        line.style.zIndex = '1000';
        line.style.pointerEvents = 'none';
        
        document.body.appendChild(line);
    }

    // 移除连接线
    removeConnectionLine() {
        const existingLine = document.getElementById('active-connection-line');
        if (existingLine) {
            existingLine.remove();
        }
    }

    // 处理复制批注功能
    async handleCopyAnnotation(event) {
        event.stopPropagation(); // 阻止事件冒泡
        
        const annotationCard = event.target.closest('.annotation-card');
        const content = annotationCard.querySelector('.annotation-content').textContent;
        
        try {
            await navigator.clipboard.writeText(content);
            this.showCopySuccess(event.target);
        } catch (err) {
            // 回退到旧版复制方法
            this.fallbackCopyToClipboard(content);
            this.showCopySuccess(event.target);
        }
    }

    // 回退复制方法
    fallbackCopyToClipboard(text) {
        const textArea = document.createElement('textarea');
        textArea.value = text;
        textArea.style.position = 'fixed';
        textArea.style.left = '-999999px';
        textArea.style.top = '-999999px';
        document.body.appendChild(textArea);
        textArea.focus();
        textArea.select();
        
        try {
            document.execCommand('copy');
        } catch (err) {
            console.error('复制失败:', err);
        }
        
        document.body.removeChild(textArea);
    }

    // 显示复制成功提示
    showCopySuccess(buttonElement) {
        const originalText = buttonElement.textContent;
        buttonElement.textContent = '✓';
        buttonElement.style.color = '#27ae60';
        
        setTimeout(() => {
            buttonElement.textContent = originalText;
            buttonElement.style.color = '';
        }, 1000);
    }

    // 窗口大小变化时重新计算布局
    handleResize() {
        this.removeConnectionLine();
        if (this.activeAnnotation) {
            // 重新激活当前选中的批注对
            setTimeout(() => {
                this.activateAnnotationPair(this.activeAnnotation);
            }, 100);
        }
    }
}

// 页面加载完成后初始化系统
document.addEventListener('DOMContentLoaded', function() {
    const annotationSystem = new AnnotationSystem();
    
    // 监听窗口大小变化
    window.addEventListener('resize', () => {
        annotationSystem.handleResize();
    });
    
    // 添加键盘快捷键支持
    document.addEventListener('keydown', function(event) {
        // ESC键清除激活状态
        if (event.key === 'Escape') {
            annotationSystem.clearActiveStates();
        }
        
        // Ctrl/Cmd + H 切换批注显示
        if ((event.ctrlKey || event.metaKey) && event.key === 'h') {
            event.preventDefault();
            annotationSystem.toggleAnnotations();
        }
    });
    
    // 添加平滑滚动支持
    document.documentElement.style.scrollBehavior = 'smooth';
    
    console.log('AI批注系统已完全加载，支持以下功能：');
    console.log('- 点击高亮文本查看对应批注');
    console.log('- 点击批注查看对应原文');
    console.log('- 悬停显示连接效果');
    console.log('- 批注类型过滤');
    console.log('- 一键复制批注内容');
    console.log('- 快捷键：ESC清除选择，Ctrl+H切换显示');
    console.log('- 支持自定义文本上传和动态解析');
});

// 文本解析器类 - 支持 JSON 格式
class TextParser {
    constructor(annotationSystem) {
        this.annotationSystem = annotationSystem;
    }

    // 解析 JSON 格式的文本
    parseText(text) {
        try {
            const data = JSON.parse(text);
            
            // 验证必要字段
            if (!data.title) {
                throw new Error('缺少 title 字段');
            }
            if (!data.content || !Array.isArray(data.content)) {
                throw new Error('缺少 content 字段或格式不正确（应为数组）');
            }
            if (!data.annotations || !Array.isArray(data.annotations)) {
                throw new Error('缺少 annotations 字段或格式不正确（应为数组）');
            }

            // 验证内容格式
            this.validateContent(data.content);
            this.validateAnnotations(data.annotations);

            const parsedData = {
                title: data.title,
                content: data.content,
                annotations: data.annotations.map(ann => ({
                    ...ann,
                    type: this.normalizeType(ann.type)
                }))
            };

            return parsedData;
        } catch (error) {
            if (error instanceof SyntaxError) {
                throw new Error('JSON 格式错误，请检查语法：' + error.message);
            }
            throw error;
        }
    }

    // 验证内容格式
    validateContent(content) {
        for (let i = 0; i < content.length; i++) {
            const item = content[i];
            if (!item.id || !item.text) {
                throw new Error(`内容项 ${i + 1} 缺少 id 或 text 字段`);
            }
            if (typeof item.id !== 'number' || typeof item.text !== 'string') {
                throw new Error(`内容项 ${i + 1} 的 id 应为数字，text 应为字符串`);
            }
        }
    }

    // 验证批注格式
    validateAnnotations(annotations) {
        for (let i = 0; i < annotations.length; i++) {
            const ann = annotations[i];
            if (!ann.id || !ann.type || !ann.content) {
                throw new Error(`批注 ${i + 1} 缺少必要字段 (id, type, content)`);
            }
            if (typeof ann.id !== 'number' || typeof ann.type !== 'string' || typeof ann.content !== 'string') {
                throw new Error(`批注 ${i + 1} 字段类型不正确`);
            }
            if (ann.targetContentId && typeof ann.targetContentId !== 'number') {
                throw new Error(`批注 ${i + 1} 的 targetContentId 应为数字`);
            }
        }
    }

    // 规范化批注类型
    normalizeType(type) {
        const typeMap = {
            'summary': 'summary',
            '摘要': 'summary',
            '内容摘要': 'summary',
            'logic': 'logic',
            '逻辑': 'logic',
            '逻辑分析': 'logic',
            'grammar': 'grammar',
            '语法': 'grammar',
            '语法建议': 'grammar',
            'fact': 'fact',
            '事实': 'fact',
            '事实核查': 'fact'
        };
        
        return typeMap[type] || 'summary';
    }
}

// 内容渲染器类 - 支持 JSON 数据结构
class ContentRenderer {
    constructor(annotationSystem) {
        this.annotationSystem = annotationSystem;
    }

    // 渲染解析后的内容
    renderContent(parsedData) {
        this.renderTitle(parsedData.title);
        this.renderArticle(parsedData.content, parsedData.annotations);
        this.renderAnnotations(parsedData.annotations);
        
        // 重新初始化交互功能
        this.annotationSystem.reinitialize();
        
        // 強制觸發一次過濾更新，確保顯示正常
        setTimeout(() => {
            this.annotationSystem.filterAnnotations(this.annotationSystem.currentFilter);
        }, 100);
    }

    // 渲染标题
    renderTitle(title) {
        document.title = `${title} - AI分析结果批注系统`;
    }

    // 渲染文章内容
    renderArticle(contentItems, annotations) {
        const articleContent = document.getElementById('articleContent');
        articleContent.innerHTML = '';

        // 创建标题
        const titleElement = document.createElement('h3');
        titleElement.textContent = document.title.split(' - ')[0];
        articleContent.appendChild(titleElement);

        // 渲染每个内容项
        contentItems.forEach(contentItem => {
            const pElement = document.createElement('p');
            
            // 查找该内容项相关的批注
            const relatedAnnotations = annotations.filter(ann => 
                ann.targetContentId === contentItem.id || 
                (ann.targetText && contentItem.text.includes(ann.targetText))
            );

            if (relatedAnnotations.length > 0) {
                let processedText = contentItem.text;
                let hasSpanHighlight = false;
                
                // 处理每个相关批注
                relatedAnnotations.forEach(annotation => {
                    if (annotation.targetText && annotation.targetText.trim()) {
                        // 对于有具体目标文本的批注，高亮特定文字
                        const targetText = annotation.targetText.trim();
                        if (processedText.includes(targetText)) {
                            const regex = new RegExp(targetText.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), 'g');
                            processedText = processedText.replace(regex, 
                                `<span class="highlighted" data-annotation="${annotation.id}">${targetText}</span>`
                            );
                            hasSpanHighlight = true;
                        }
                    }
                });
                
                // 如果有 span 高亮，使用 innerHTML
                if (hasSpanHighlight) {
                    pElement.innerHTML = processedText;
                } else {
                    // 如果没有指定目标文本或未找到匹配，高亮整个段落
                    pElement.textContent = contentItem.text;
                    pElement.className = 'highlighted';
                    // 使用第一个相关批注的 ID
                    pElement.setAttribute('data-annotation', relatedAnnotations[0].id);
                }
            } else {
                // 没有批注的段落
                pElement.textContent = contentItem.text;
            }
            
            articleContent.appendChild(pElement);
        });
    }

    // 渲染批注
    renderAnnotations(annotations) {
        const annotationsContainer = document.getElementById('annotationsContainer');
        annotationsContainer.innerHTML = '';

        annotations.forEach(annotation => {
            const card = this.createAnnotationCard(annotation);
            annotationsContainer.appendChild(card);
        });
    }

    // 创建批注卡片
    createAnnotationCard(annotation) {
        const card = document.createElement('div');
        card.className = 'annotation-card';
        card.setAttribute('data-id', annotation.id);
        card.setAttribute('data-type', annotation.type);

        const typeNames = {
            'summary': '内容摘要',
            'logic': '逻辑分析',
            'grammar': '语法建议',
            'fact': '事实核查'
        };

        // 构建附加信息
        let additionalInfo = '';
        if (annotation.targetContentId) {
            additionalInfo += `<br><small style="color: #666; font-style: italic;">关联段落: ${annotation.targetContentId}</small>`;
        }
        if (annotation.targetText) {
            additionalInfo += `<br><small style="color: #666; font-style: italic;">目标文本: "${annotation.targetText}"</small>`;
        }

        card.innerHTML = `
            <div class="annotation-header">
                <span class="annotation-type ${annotation.type}">${typeNames[annotation.type] || '其他'}</span>
                <button class="copy-btn" title="复制批注">📋</button>
            </div>
            <div class="annotation-content">
                ${annotation.content}
                ${additionalInfo}
            </div>
        `;

        return card;
    }
}

// 上传管理器类
class UploadManager {
    constructor(annotationSystem) {
        this.annotationSystem = annotationSystem;
        this.parser = new TextParser(annotationSystem);
        this.renderer = new ContentRenderer(annotationSystem);
        this.setupUploadInterface();
    }

    setupUploadInterface() {
        // 上传按钮事件
        const uploadBtn = document.getElementById('uploadBtn');
        const modal = document.getElementById('uploadModal');
        const closeModal = document.getElementById('closeModal');
        const cancelBtn = document.getElementById('cancelBtn');
        const processBtn = document.getElementById('processBtn');

        uploadBtn?.addEventListener('click', () => this.showModal());
        closeModal?.addEventListener('click', () => this.hideModal());
        cancelBtn?.addEventListener('click', () => this.hideModal());
        processBtn?.addEventListener('click', () => this.processText());

        // 标签页切换
        const tabBtns = document.querySelectorAll('.tab-btn');
        tabBtns.forEach(btn => {
            btn.addEventListener('click', (e) => this.switchTab(e.target.dataset.tab));
        });

        // 文件拖拽功能
        const fileDropZone = document.getElementById('fileDropZone');
        const fileInput = document.getElementById('fileInput');

        fileDropZone?.addEventListener('click', () => fileInput?.click());
        fileDropZone?.addEventListener('dragover', (e) => this.handleDragOver(e));
        fileDropZone?.addEventListener('drop', (e) => this.handleFileDrop(e));
        fileInput?.addEventListener('change', (e) => this.handleFileSelect(e));

        // 键盘快捷键
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape' && !modal?.classList.contains('hidden')) {
                this.hideModal();
            }
        });
    }

    showModal() {
        const modal = document.getElementById('uploadModal');
        modal?.classList.remove('hidden');
    }

    hideModal() {
        const modal = document.getElementById('uploadModal');
        modal?.classList.add('hidden');
        // 清空输入
        const textInput = document.getElementById('textInput');
        const fileInput = document.getElementById('fileInput');
        if (textInput) textInput.value = '';
        if (fileInput) fileInput.value = '';
    }

    switchTab(tabName) {
        // 更新标签按钮状态
        document.querySelectorAll('.tab-btn').forEach(btn => {
            btn.classList.remove('active');
        });
        document.querySelector(`[data-tab="${tabName}"]`)?.classList.add('active');

        // 更新标签内容显示
        document.querySelectorAll('.tab-content').forEach(content => {
            content.classList.remove('active');
        });
        document.getElementById(`${tabName}Tab`)?.classList.add('active');
    }

    handleDragOver(e) {
        e.preventDefault();
        e.stopPropagation();
        e.currentTarget.classList.add('drag-over');
    }

    handleFileDrop(e) {
        e.preventDefault();
        e.stopPropagation();
        e.currentTarget.classList.remove('drag-over');
        
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            this.readFile(files[0]);
        }
    }

    handleFileSelect(e) {
        const file = e.target.files[0];
        if (file) {
            this.readFile(file);
        }
    }

    readFile(file) {
        const reader = new FileReader();
        reader.onload = (e) => {
            const textInput = document.getElementById('textInput');
            if (textInput) {
                textInput.value = e.target.result;
                this.switchTab('text');
            }
        };
        reader.readAsText(file, 'UTF-8');
    }

    processText() {
        const textInput = document.getElementById('textInput');
        const text = textInput?.value.trim();

        if (!text) {
            alert('请输入要处理的文本内容');
            return;
        }

        try {
            const parsedData = this.parser.parseText(text);
            this.renderer.renderContent(parsedData);
            this.hideModal();
            
            // 显示成功消息
            this.showSuccessMessage(parsedData.annotations.length);
        } catch (error) {
            alert(`解析错误: ${error.message}`);
        }
    }

    showSuccessMessage(annotationCount) {
        const message = document.createElement('div');
        message.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            background: #27ae60;
            color: white;
            padding: 15px 25px;
            border-radius: 8px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.2);
            z-index: 1001;
            transition: all 0.3s ease;
        `;
        message.textContent = `✅ 成功解析文本，生成了 ${annotationCount} 条批注`;
        document.body.appendChild(message);

        setTimeout(() => {
            message.style.opacity = '0';
            message.style.transform = 'translateX(100%)';
            setTimeout(() => message.remove(), 300);
        }, 3000);
    }
}

// 系统初始化
document.addEventListener('DOMContentLoaded', function() {
    // 创建主系统实例
    const annotationSystem = new AnnotationSystem();
    
    // 创建上传管理器实例
    const uploadManager = new UploadManager(annotationSystem);
    
    // 添加平滑滚动支持
    document.documentElement.style.scrollBehavior = 'smooth';
    
    console.log('AI批注系统已完全加载，支持以下功能：');
    console.log('- 点击高亮文本查看对应批注');
    console.log('- 点击批注查看对应原文');
    console.log('- 悬停显示连接效果');
    console.log('- 批注类型过滤');
    console.log('- 一键复制批注内容');
    console.log('- 快捷键：ESC清除选择，Ctrl+H切换显示');
    console.log('- 支持 JSON 格式文本上传和动态解析');
});
