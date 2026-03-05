import { useState } from 'react';
import { useAppStore } from '../stores/appStore';
import { useChapters, useCharacters, useCreateChapter } from '../hooks/useApi';
import {
  DndContext,
  closestCenter,
  KeyboardSensor,
  PointerSensor,
  useSensor,
  useSensors,
  DragEndEvent,
} from '@dnd-kit/core';
import {
  SortableContext,
  sortableKeyboardCoordinates,
  verticalListSortingStrategy,
  useSortable,
} from '@dnd-kit/sortable';
import { CSS } from '@dnd-kit/utilities';
import {
  ChevronDown,
  ChevronRight,
  BookOpen,
  Users,
  Lightbulb,
  Plus,
  FileText,
  GripVertical,
} from 'lucide-react';
import { Chapter, Character } from '../types';

// 可折叠区块
function CollapsibleSection({
  title,
  icon: Icon,
  children,
  defaultOpen = true,
}: {
  title: string;
  icon: typeof BookOpen;
  children: React.ReactNode;
  defaultOpen?: boolean;
}) {
  const [isOpen, setIsOpen] = useState(defaultOpen);

  return (
    <div className="border-b border-gray-700">
      <div
        className="flex items-center gap-2 px-3 py-2 cursor-pointer hover:bg-gray-700"
        onClick={() => setIsOpen(!isOpen)}
      >
        {isOpen ? <ChevronDown size={16} /> : <ChevronRight size={16} />}
        <Icon size={16} />
        <span className="text-sm font-medium">{title}</span>
      </div>
      {isOpen && <div className="pb-2">{children}</div>}
    </div>
  );
}

// 可排序章节项
function SortableChapterItem({
  chapter,
  isActive,
  onClick,
}: {
  chapter: Chapter;
  isActive: boolean;
  onClick: () => void;
}) {
  const {
    attributes,
    listeners,
    setNodeRef,
    transform,
    transition,
    isDragging,
  } = useSortable({ id: chapter.id });

  const style = {
    transform: CSS.Transform.toString(transform),
    transition,
    opacity: isDragging ? 0.5 : 1,
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'draft':
        return '✍️';
      case 'revised':
        return '📝';
      case 'final':
        return '✅';
      default:
        return '📋';
    }
  };

  return (
    <div
      ref={setNodeRef}
      style={style}
      className={`group px-4 py-2 text-sm cursor-pointer flex items-center justify-between ${
        isActive ? 'bg-gray-700 text-orange-400' : 'hover:bg-gray-750'
      }`}
      onClick={onClick}
    >
      <div className="flex items-center gap-2 min-w-0 flex-1">
        <button
          {...attributes}
          {...listeners}
          className="opacity-0 group-hover:opacity-100 cursor-grab active:cursor-grabbing shrink-0"
        >
          <GripVertical size={14} className="text-gray-500" />
        </button>
        <span className="truncate">{chapter.title || `第 ${chapter.chapter_number} 章`}</span>
      </div>
      <div className="flex items-center gap-2 shrink-0">
        <span className="text-xs text-gray-500">{chapter.content?.length || 0}</span>
        <span className="text-xs">{getStatusIcon(chapter.status)}</span>
      </div>
    </div>
  );
}

// 角色项
function CharacterItem({ character }: { character: Character }) {
  const roleColors = {
    protagonist: 'bg-red-900/30 text-red-400',
    supporting: 'bg-blue-900/30 text-blue-400',
    antagonist: 'bg-purple-900/30 text-purple-400',
  };

  const roleLabels = {
    protagonist: '主',
    supporting: '配',
    antagonist: '反',
  };

  return (
    <div className="px-4 py-2 text-sm hover:bg-gray-750 cursor-pointer group">
      <div className="flex items-center gap-2">
        <span
          className={`w-5 h-5 rounded text-xs flex items-center justify-center ${
            roleColors[character.role]
          }`}
        >
          {roleLabels[character.role]}
        </span>
        <span className="font-medium">{character.name}</span>
      </div>
      {character.personality && (
        <div className="text-xs text-gray-500 mt-0.5 truncate pl-7">
          {character.personality}
        </div>
      )}
    </div>
  );
}

export default function ProjectTree() {
  const { currentProject, currentChapter, setCurrentChapter } = useAppStore();
  const projectId = currentProject?.id || null;

  const { data: chapters = [], isLoading: chaptersLoading } = useChapters(projectId);
  const { data: characters = [], isLoading: charactersLoading } = useCharacters(projectId);

  const createChapter = useCreateChapter();

  const sensors = useSensors(
    useSensor(PointerSensor),
    useSensor(KeyboardSensor, {
      coordinateGetter: sortableKeyboardCoordinates,
    })
  );

  const handleDragEnd = (event: DragEndEvent) => {
    const { active, over } = event;
    if (over && active.id !== over.id) {
      console.log('Reorder:', active.id, over.id);
    }
  };

  const handleAddChapter = () => {
    if (!projectId) return;
    const nextNumber = (chapters?.length || 0) + 1;
    createChapter.mutate({
      project_id: projectId,
      chapter_number: nextNumber,
      title: `第 ${nextNumber} 章`,
    });
  };

  return (
    <div className="h-full flex flex-col">
      {/* Chapter Section */}
      <CollapsibleSection title="章节大纲" icon={FileText} defaultOpen={true}>
        <button
          onClick={handleAddChapter}
          className="w-full mx-3 py-1.5 border border-dashed border-gray-600 rounded text-gray-400 text-xs hover:border-orange-500 hover:text-orange-400 transition-colors flex items-center justify-center gap-1"
          style={{ width: 'calc(100% - 24px)' }}
        >
          <Plus size={14} />
          添加章节
        </button>

        {chaptersLoading ? (
          <div className="text-center text-gray-500 py-4 text-xs">加载中...</div>
        ) : chapters.length === 0 ? (
          <div className="text-center text-gray-500 py-4 text-xs">暂无章节</div>
        ) : (
          <DndContext
            sensors={sensors}
            collisionDetection={closestCenter}
            onDragEnd={handleDragEnd}
          >
            <SortableContext
              items={chapters.map((c) => c.id)}
              strategy={verticalListSortingStrategy}
            >
              {chapters.map((chapter) => (
                <SortableChapterItem
                  key={chapter.id}
                  chapter={chapter}
                  isActive={currentChapter?.id === chapter.id}
                  onClick={() => setCurrentChapter(chapter)}
                />
              ))}
            </SortableContext>
          </DndContext>
        )}
      </CollapsibleSection>

      {/* Characters Section */}
      <CollapsibleSection title="角色设定" icon={Users} defaultOpen={false}>
        <button
          className="w-full mx-3 py-1.5 border border-dashed border-gray-600 rounded text-gray-400 text-xs hover:border-orange-500 hover:text-orange-400 transition-colors flex items-center justify-center gap-1"
          style={{ width: 'calc(100% - 24px)' }}
        >
          <Plus size={14} />
          添加角色
        </button>

        {charactersLoading ? (
          <div className="text-center text-gray-500 py-4 text-xs">加载中...</div>
        ) : characters.length === 0 ? (
          <div className="text-center text-gray-500 py-4 text-xs">暂无角色</div>
        ) : (
          <div className="mt-1">
            {characters.map((character) => (
              <CharacterItem key={character.id} character={character} />
            ))}
          </div>
        )}
      </CollapsibleSection>

      {/* Foreshadowing Section */}
      <CollapsibleSection title="伏笔管理" icon={Lightbulb} defaultOpen={false}>
        <div className="px-4 py-4 text-center text-gray-500 text-xs">
          伏笔功能开发中...
        </div>
      </CollapsibleSection>
    </div>
  );
}