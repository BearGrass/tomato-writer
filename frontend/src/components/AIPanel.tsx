import { useState, useRef, useEffect } from 'react';
import { useAppStore } from '../stores/appStore';
import { useAICheck, streamAIContinue } from '../hooks/useApi';
import {
  Zap,
  Anchor,
  Send,
  Wand2,
  Bot,
  User,
  Loader2,
  CheckCircle,
  AlertCircle,
  Flame,
  Scissors,
} from 'lucide-react';

// 健康度进度条组件
function HealthBar({
  label,
  score,
}: {
  label: string;
  score: number;
}) {
  const getColor = (score: number) => {
    if (score >= 80) return 'bg-green-500';
    if (score >= 60) return 'bg-yellow-500';
    return 'bg-red-500';
  };

  const getIconColor = (score: number) => {
    if (score >= 80) return 'text-green-500';
    if (score >= 60) return 'text-yellow-500';
    return 'text-red-500';
  };

  const IconComponent = score >= 60 ? CheckCircle : AlertCircle;

  return (
    <div className="flex items-center justify-between text-xs">
      <span className="text-gray-400">{label}</span>
      <div className="flex items-center gap-2">
        <div className="w-20 h-1.5 bg-gray-700 rounded-full overflow-hidden">
          <div
            className={`h-full ${getColor(score)}`}
            style={{ width: `${score}%` }}
          />
        </div>
        <IconComponent size={12} className={getIconColor(score)} />
      </div>
    </div>
  );
}

// 快捷操作按钮
function QuickButton({
  icon: Icon,
  label,
  onClick,
  loading = false,
}: {
  icon: typeof Wand2;
  label: string;
  onClick: () => void;
  loading?: boolean;
}) {
  return (
    <button
      onClick={onClick}
      disabled={loading}
      className="px-2 py-2 bg-gray-700 rounded text-xs hover:bg-gray-600 flex items-center justify-center gap-1 disabled:opacity-50 transition-colors"
    >
      {loading ? <Loader2 size={12} className="animate-spin" /> : <Icon size={12} />}
      {label}
    </button>
  );
}

export default function AIPanel() {
  const { healthDashboard, aiMessages, addAIMessage, editorContent } = useAppStore();

  const [input, setInput] = useState('');
  const [isStreaming, setIsStreaming] = useState(false);
  const [streamContent, setStreamContent] = useState('');
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const aiCheck = useAICheck();

  // 默认健康度数据
  const metrics = {
    shuang: healthDashboard?.shuang_score || 85,
    pacing: healthDashboard?.pacing_score || 92,
    hook: healthDashboard?.hook_score || 65,
    aiTone: healthDashboard ? 100 - (healthDashboard.total_score || 0) : 18,
  };

  // 自动滚动到底部
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [aiMessages, streamContent]);

  // 检测爽点
  const handleCheckShuang = async () => {
    if (!editorContent) return;
    addAIMessage({ role: 'user', content: '分析爽点密度' });
    try {
      const result = await aiCheck.mutateAsync({
        text: editorContent,
        check_type: 'shuang',
      });
      const typedResult = result as { score: number; summary: string };
      addAIMessage({
        role: 'assistant',
        content: `爽点评分：${typedResult.score}分\n${typedResult.summary}`,
      });
    } catch {
      addAIMessage({ role: 'assistant', content: '检测失败，请重试' });
    }
  };

  // 检测节奏
  const handleCheckPacing = async () => {
    if (!editorContent) return;
    addAIMessage({ role: 'user', content: '分析节奏' });
    try {
      const result = await aiCheck.mutateAsync({
        text: editorContent,
        check_type: 'pacing',
      });
      const typedResult = result as { score: number; summary: string };
      addAIMessage({
        role: 'assistant',
        content: `节奏评分：${typedResult.score}分\n${typedResult.summary}`,
      });
    } catch {
      addAIMessage({ role: 'assistant', content: '检测失败，请重试' });
    }
  };

  // AI 续写（流式）
  const handleContinue = async () => {
    if (!editorContent || isStreaming) return;

    setInput('');
    setIsStreaming(true);
    setStreamContent('');

    try {
      await streamAIContinue(
        { context: editorContent.slice(-1000), stream: true },
        (chunk) => setStreamContent((prev) => prev + chunk),
        () => {
          setIsStreaming(false);
          addAIMessage({ role: 'assistant', content: streamContent });
          setStreamContent('');
        }
      );
    } catch {
      setIsStreaming(false);
      addAIMessage({ role: 'assistant', content: '续写失败，请重试' });
    }
  };

  // 发送消息
  const handleSend = async () => {
    if (!input.trim() || isStreaming) return;

    const userMessage = input.trim();
    setInput('');
    addAIMessage({ role: 'user', content: userMessage });

    if (userMessage.includes('续写')) {
      await handleContinue();
    } else if (userMessage.includes('爽点')) {
      await handleCheckShuang();
    } else if (userMessage.includes('节奏')) {
      await handleCheckPacing();
    } else {
      await handleContinue();
    }
  };

  return (
    <div className="h-full flex flex-col">
      {/* Metrics Panel */}
      <div className="p-4 border-b border-gray-700">
        <div className="text-sm font-medium mb-3 flex items-center gap-2">
          <Zap size={16} className="text-orange-400" />
          本章健康度
        </div>
        <div className="space-y-2">
          <HealthBar label="爽点密度" score={metrics.shuang} />
          <HealthBar label="节奏流畅" score={metrics.pacing} />
          <HealthBar label="钩子强度" score={metrics.hook} />
          <HealthBar label="AI痕迹" score={100 - metrics.aiTone} />
        </div>
      </div>

      {/* Quick Actions */}
      <div className="p-4 border-b border-gray-700">
        <div className="text-sm font-medium mb-3">快捷操作</div>
        <div className="grid grid-cols-2 gap-2">
          <QuickButton
            icon={Wand2}
            label="续写"
            onClick={handleContinue}
            loading={isStreaming}
          />
          <QuickButton
            icon={Flame}
            label="加爽点"
            onClick={handleCheckShuang}
            loading={aiCheck.isPending}
          />
          <QuickButton
            icon={Anchor}
            label="加钩子"
            onClick={() => addAIMessage({ role: 'user', content: '生成本章钩子' })}
          />
          <QuickButton
            icon={Scissors}
            label="精简"
            onClick={() => addAIMessage({ role: 'user', content: '精简当前选中内容' })}
          />
        </div>
      </div>

      {/* Chat Area */}
      <div className="flex-1 flex flex-col overflow-hidden">
        <div className="flex-1 overflow-y-auto p-4 space-y-3">
          {aiMessages.length === 0 && !streamContent ? (
            <div className="bg-gray-700 rounded-lg p-3 text-sm">
              <div className="text-orange-400 text-xs mb-1 flex items-center gap-1">
                <Bot size={12} /> AI 助手
              </div>
              <div className="text-gray-300">
                检测到章末钩子较弱，建议在结尾增加悬念，例如暗示接下来将有重大转折。
              </div>
            </div>
          ) : (
            <>
              {aiMessages.map((msg) => (
                <div
                  key={msg.id}
                  className={`rounded-lg p-3 text-sm ${
                    msg.role === 'user'
                      ? 'bg-gray-750 ml-4'
                      : 'bg-gray-700'
                  }`}
                >
                  <div
                    className={`text-xs mb-1 flex items-center gap-1 ${
                      msg.role === 'user' ? 'text-blue-400' : 'text-orange-400'
                    }`}
                  >
                    {msg.role === 'user' ? (
                      <>
                        <User size={12} /> 你
                      </>
                    ) : (
                      <>
                        <Bot size={12} /> AI 助手
                      </>
                    )}
                  </div>
                  <div className="text-gray-300 whitespace-pre-wrap">{msg.content}</div>
                </div>
              ))}
              {streamContent && (
                <div className="bg-gray-700 rounded-lg p-3 text-sm">
                  <div className="text-orange-400 text-xs mb-1 flex items-center gap-1">
                    <Bot size={12} /> AI 助手
                  </div>
                  <div className="text-gray-300 whitespace-pre-wrap">
                    {streamContent}
                    <span className="animate-pulse">▊</span>
                  </div>
                </div>
              )}
            </>
          )}
          <div ref={messagesEndRef} />
        </div>

        {/* Input Area */}
        <div className="p-4 border-t border-gray-700">
          <div className="flex gap-2">
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && handleSend()}
              placeholder="告诉AI你的想法..."
              disabled={isStreaming}
              className="flex-1 bg-gray-700 border border-gray-600 rounded px-3 py-2 text-sm focus:outline-none focus:border-orange-500 disabled:opacity-50"
            />
            <button
              onClick={handleSend}
              disabled={!input.trim() || isStreaming}
              className="p-2 bg-orange-600 rounded hover:bg-orange-500 transition-colors disabled:opacity-50"
            >
              {isStreaming ? (
                <Loader2 size={16} className="animate-spin" />
              ) : (
                <Send size={16} />
              )}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}