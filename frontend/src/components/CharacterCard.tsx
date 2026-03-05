import { useState } from 'react';
import { Character, CharacterUpdate } from '../types';
import { useUpdateCharacter, useDeleteCharacter } from '../hooks/useApi';
import { Edit2, Trash2 } from 'lucide-react';

interface CharacterCardProps {
  character: Character;
  projectId: number;
  onClick?: () => void;
}

export default function CharacterCard({ character, projectId, onClick }: CharacterCardProps) {
  const [isEditing, setIsEditing] = useState(false);
  const [editData, setEditData] = useState<CharacterUpdate>({
    name: character.name,
    personality: character.personality,
    speech_style: character.speech_style,
    background: character.background,
  });

  const updateCharacter = useUpdateCharacter();
  const deleteCharacter = useDeleteCharacter();

  const roleColors = {
    protagonist: {
      bg: 'bg-red-50',
      border: 'border-red-200',
      badge: 'bg-red-100 text-red-700',
      avatar: 'bg-red-100 text-red-600',
    },
    supporting: {
      bg: 'bg-blue-50',
      border: 'border-blue-200',
      badge: 'bg-blue-100 text-blue-700',
      avatar: 'bg-blue-100 text-blue-600',
    },
    antagonist: {
      bg: 'bg-purple-50',
      border: 'border-purple-200',
      badge: 'bg-purple-100 text-purple-700',
      avatar: 'bg-purple-100 text-purple-600',
    },
  };

  const roleLabels = {
    protagonist: '主角',
    supporting: '配角',
    antagonist: '反派',
  };

  const colors = roleColors[character.role];

  const handleSave = async () => {
    await updateCharacter.mutateAsync({
      id: character.id,
      data: editData,
      projectId,
    });
    setIsEditing(false);
  };

  const handleDelete = async () => {
    if (confirm(`确定删除角色 "${character.name}" 吗？`)) {
      await deleteCharacter.mutateAsync({ id: character.id, projectId });
    }
  };

  if (isEditing) {
    return (
      <div className={`p-4 rounded-lg border ${colors.border} ${colors.bg}`}>
        <div className="space-y-3">
          <div>
            <label className="text-xs text-gray-500">姓名</label>
            <input
              type="text"
              value={editData.name || ''}
              onChange={(e) => setEditData({ ...editData, name: e.target.value })}
              className="w-full mt-1 px-2 py-1.5 border border-gray-200 rounded text-sm"
            />
          </div>
          <div>
            <label className="text-xs text-gray-500">性格</label>
            <textarea
              value={editData.personality || ''}
              onChange={(e) => setEditData({ ...editData, personality: e.target.value })}
              className="w-full mt-1 px-2 py-1.5 border border-gray-200 rounded text-sm"
              rows={2}
            />
          </div>
          <div>
            <label className="text-xs text-gray-500">说话风格</label>
            <input
              type="text"
              value={editData.speech_style || ''}
              onChange={(e) => setEditData({ ...editData, speech_style: e.target.value })}
              className="w-full mt-1 px-2 py-1.5 border border-gray-200 rounded text-sm"
              placeholder="例如：说话简洁、喜欢用成语..."
            />
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button
              onClick={() => setIsEditing(false)}
              className="px-3 py-1.5 text-sm text-gray-600 hover:bg-gray-100 rounded"
            >
              取消
            </button>
            <button
              onClick={handleSave}
              disabled={updateCharacter.isPending}
              className="px-3 py-1.5 text-sm bg-purple-500 text-white rounded hover:bg-purple-600 disabled:opacity-50"
            >
              {updateCharacter.isPending ? '保存中...' : '保存'}
            </button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div
      className={`group p-4 rounded-lg border ${colors.border} ${colors.bg} hover:shadow-sm transition-shadow cursor-pointer`}
      onClick={onClick}
    >
      <div className="flex items-start gap-3">
        {/* Avatar */}
        <div className={`w-12 h-12 rounded-full flex items-center justify-center text-lg font-bold ${colors.avatar}`}>
          {character.name.charAt(0)}
        </div>

        {/* Info */}
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2">
            <h4 className="font-medium text-gray-900">{character.name}</h4>
            <span className={`text-xs px-2 py-0.5 rounded ${colors.badge}`}>
              {roleLabels[character.role]}
            </span>
          </div>

          {character.personality && (
            <p className="text-sm text-gray-600 mt-1 line-clamp-2">{character.personality}</p>
          )}

          {character.speech_style && (
            <p className="text-xs text-gray-400 mt-1">
              说话风格：{character.speech_style}
            </p>
          )}
        </div>

        {/* Actions */}
        <div className="opacity-0 group-hover:opacity-100 flex gap-1">
          <button
            onClick={(e) => {
              e.stopPropagation();
              setIsEditing(true);
            }}
            className="p-1.5 hover:bg-white rounded text-gray-400 hover:text-gray-600"
            title="编辑"
          >
            <Edit2 size={14} />
          </button>
          <button
            onClick={(e) => {
              e.stopPropagation();
              handleDelete();
            }}
            className="p-1.5 hover:bg-white rounded text-gray-400 hover:text-red-500"
            title="删除"
          >
            <Trash2 size={14} />
          </button>
        </div>
      </div>

      {/* Current status */}
      {character.current_status && Object.keys(character.current_status).length > 0 && (
        <div className="mt-3 pt-3 border-t border-gray-200">
          <div className="text-xs text-gray-500">当前状态</div>
          <div className="text-sm text-gray-700 mt-1">
            {JSON.stringify(character.current_status)}
          </div>
        </div>
      )}
    </div>
  );
}