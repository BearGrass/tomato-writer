import { useState } from 'react';
import { useEditor, EditorContent, BubbleMenu } from '@tiptap/react';
import StarterKit from '@tiptap/starter-kit';
import Placeholder from '@tiptap/extension-placeholder';
import CharacterCount from '@tiptap/extension-character-count';
import { useAppStore } from '../stores/appStore';
import { useEffect, useCallback } from 'react';
import { Wand2, RefreshCw, Scissors, Flame, Anchor } from 'lucide-react';

interface EditorProps {
  onSelectionChange?: (text: string) => void;
}

export default function Editor({ onSelectionChange }: EditorProps) {
  const { currentChapter, setEditorContent, setSelectedText } = useAppStore();
  const [activeTab, setActiveTab] = useState<'write' | 'outline' | 'check'>('write');

  const editor = useEditor({
    extensions: [
      StarterKit,
      Placeholder.configure({
        placeholder: '开始写作...',
      }),
      CharacterCount,
    ],
    content: currentChapter?.content || '',
    onUpdate: ({ editor }) => {
      const content = editor.getHTML();
      setEditorContent(content);
    },
    onSelectionUpdate: ({ editor }) => {
      const { from, to } = editor.state.selection;
      const text = editor.state.doc.textBetween(from, to);
      setSelectedText(text);
      onSelectionChange?.(text);
    },
  });

  // 当章节切换时更新内容
  useEffect(() => {
    if (editor && currentChapter) {
      editor.commands.setContent(currentChapter.content || '');
    }
  }, [editor, currentChapter?.id]);

  const handleContinue = useCallback(() => {
    if (!editor) return;
    const text = editor.getText();
    const lastChars = text.slice(-1000);
    console.log('Continue writing from:', lastChars);
  }, [editor]);

  const handleRewrite = useCallback((instruction: string) => {
    if (!editor) return;
    const { from, to } = editor.state.selection;
    if (from === to) return;
    const selectedText = editor.state.doc.textBetween(from, to);
    console.log('Rewrite:', selectedText, instruction);
  }, [editor]);

  const statusColors = {
    outline: 'bg-gray-600 text-gray-300',
    draft: 'bg-yellow-600/20 text-yellow-400',
    revised: 'bg-blue-600/20 text-blue-400',
    final: 'bg-green-600/20 text-green-400',
  };

  const statusLabels = {
    outline: '大纲',
    draft: '草稿',
    revised: '修订',
    final: '定稿',
  };

  if (!currentChapter) {
    return (
      <div className="h-full flex items-center justify-center text-gray-400">
        <div className="text-center">
          <div className="text-6xl mb-4">🍅</div>
          <p className="text-lg">选择一个章节开始写作</p>
          <p className="text-sm mt-2 text-gray-500">或创建新项目</p>
        </div>
      </div>
    );
  }

  return (
    <div className="h-full flex flex-col">
      {/* Tab Bar */}
      <div className="bg-gray-800 border-b border-gray-700 px-4 flex gap-4 shrink-0">
        {[
          { id: 'write', label: '✍️ 写作' },
          { id: 'outline', label: '📋 大纲' },
          { id: 'check', label: '🔍 检查' },
        ].map((tab) => (
          <button
            key={tab.id}
            className={`py-2 px-1 text-sm border-b-2 transition-colors ${
              activeTab === tab.id
                ? 'border-orange-500 text-orange-400'
                : 'border-transparent text-gray-400 hover:text-gray-200'
            }`}
            onClick={() => setActiveTab(tab.id as typeof activeTab)}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {/* Editor Header */}
      <div className="bg-gray-800/50 border-b border-gray-700 px-4 py-2 flex items-center justify-between shrink-0">
        <div className="flex items-center gap-3">
          <h2 className="font-medium">
            第 {currentChapter.chapter_number} 章
            {currentChapter.title && `：${currentChapter.title}`}
          </h2>
          <span className={`text-xs px-2 py-0.5 rounded ${statusColors[currentChapter.status]}`}>
            {statusLabels[currentChapter.status]}
          </span>
        </div>
        <div className="text-xs text-gray-400">
          {editor?.storage.characterCount.characters() || 0} 字
        </div>
      </div>

      {/* Editor Content */}
      <div className="flex-1 overflow-y-auto">
        <div className="max-w-2xl mx-auto py-6 px-4">
          <EditorContent
            editor={editor}
            className="prose prose-invert max-w-none min-h-[400px] focus:outline-none prose-p:text-gray-200 prose-p:leading-relaxed"
          />
        </div>
      </div>

      {/* Bottom Status Bar */}
      <div className="bg-gray-800 border-t border-gray-700 px-4 py-2 flex items-center justify-between text-xs shrink-0">
        <div className="flex items-center gap-4 text-gray-400">
          <span>字数: {editor?.storage.characterCount.characters() || 0}</span>
          <span>第 {currentChapter.chapter_number} 章</span>
        </div>
        <div className="flex items-center gap-2">
          <span className="text-gray-500">出场角色:</span>
          <span className="px-2 py-0.5 bg-gray-700 rounded">陆言</span>
          <span className="px-2 py-0.5 bg-gray-700 rounded">苏婉</span>
        </div>
      </div>

      {/* Floating action buttons */}
      <div className="fixed bottom-20 right-80 flex gap-2">
        <button
          onClick={handleContinue}
          className="p-3 bg-orange-600 text-white rounded-full shadow-lg hover:bg-orange-500 transition-colors"
          title="AI 续写"
        >
          <Wand2 size={18} />
        </button>
      </div>

      {/* Bubble menu for selection */}
      {editor && (
        <BubbleMenu
          editor={editor}
          tippyOptions={{ duration: 150 }}
          className="flex items-center gap-1 bg-gray-800 rounded-lg shadow-xl border border-gray-700 p-1"
        >
          <button
            onClick={() => handleRewrite('改写得更生动')}
            className="p-2 hover:bg-gray-700 rounded text-sm flex items-center gap-1 text-gray-300"
            title="AI 改写"
          >
            <RefreshCw size={14} />
            改写
          </button>
          <button
            onClick={() => handleRewrite('加爽点')}
            className="p-2 hover:bg-gray-700 rounded text-sm flex items-center gap-1 text-gray-300"
            title="加爽点"
          >
            <Flame size={14} />
            爽点
          </button>
          <button
            onClick={() => handleRewrite('加钩子')}
            className="p-2 hover:bg-gray-700 rounded text-sm flex items-center gap-1 text-gray-300"
            title="加钩子"
          >
            <Anchor size={14} />
            钩子
          </button>
          <button
            onClick={() => handleRewrite('精简')}
            className="p-2 hover:bg-gray-700 rounded text-sm flex items-center gap-1 text-gray-300"
            title="精简"
          >
            <Scissors size={14} />
            精简
          </button>
        </BubbleMenu>
      )}
    </div>
  );
}