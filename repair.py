import argparse
import builtins
import copy
import ctypes
import hashlib
import json
import os
import platform
import struct
import sys
import zlib
from pathlib import Path


def detect_chinese():
    try:
        return ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3ff == 0x04
    except (AttributeError, OSError):
        import locale
        return (locale.getlocale()[0] or '').lower().startswith(('zh', 'chinese'))


CHINESE = detect_chinese()
TRANSLATIONS = {
    'Phantom Blade Zero - BaiShanMiWen Repair': '影之刃零 - 白山秘闻修复工具',
    'Repair the verified Yubi / BaiShanMiWen failure route. Never overwrites input.': '修复已验证的玉璧／白山秘闻失败路线。不会覆盖原存档。',
    'Read-only inspection, no output files': '只读检查，不生成修复文件',
    'show this help message and exit': '显示帮助并退出',
    'usage: ': '用法：',
    'options:': '选项：',
    'error: ': '错误：',
    'Invalid block header': '存档数据块头无效',
    'No authenticated key found in ': '未能从该程序找到通过认证的密钥：',
    'Slot exceeds safety size limit': '槽位大小超过安全限制',
    'Oodle decompression failed': 'Oodle 解压失败',
    'Only PBZS v3 flags=1 supported': '仅支持 PBZS v3、flags=1 的存档',
    'Directory/header mismatch': '存档目录与文件头不一致',
    'Invalid slot table': '槽位目录无效',
    'Unsupported compression algorithm': '不支持的压缩算法',
    'Slot size mismatch': '槽位大小不一致',
    'Invalid directory tiling': '存档目录偏移或总长度校验失败',
    'Expected exactly one BaiShanMiWen quest': '应当恰好存在一条白山秘闻任务记录',
    'Not the supported failed state': '不属于支持的失败状态',
    'Quest is not failed': '任务并非失败状态',
    'Unexpected completed quest branches': '已完成任务分支与已验证状态不符',
    'Unexpected quest branch structure': '任务分支结构与已验证状态不符',
    'Unexpected quest state machine nodes': '存在未预期的任务状态节点',
    'Shared flow actor tags differ': '共享事件角色标签与已验证状态不符',
    'NPC event data differs': '毕桃桃事件数据与已验证状态不符',
    'Boss component differs': '玉璧组件数据与已验证状态不符',
    'NPC is not in dead state': '毕桃桃并非死亡状态',
    'Unexpected NPC sequence': '毕桃桃存在未预期的剧情序列',
    'Boss spawner data differs': '玉璧生成器数据与已验证状态不符',
    'Required battle/failure node absent': '缺少必要的战斗或失败节点',
    'Required global tag absent': '缺少必要的全局事件标签',
    'Unknown shared flow node': '存在未知的共享事件节点',
    'Only verified cycle 0 / difficulty 2 supported': '仅支持已验证的首周目（内部值 0）／破局者难度（内部值 2）',
    'Boss class path differs': '玉璧角色类路径不符',
    'Unexpected boss record cycles/difficulties': '玉璧战绩存在未预期的周目或难度',
    'Boss attempt/kill structure differs': '玉璧挑战次数或击杀记录不符',
    'Missing or invalid required field: ': '必要字段缺失或无效：',
    'Selected slot is not eligible': '所选槽位不符合修复条件',
    'Inventory changed unexpectedly': '校验失败：物品栏发生意外变化',
    'Game metadata changed unexpectedly': '校验失败：游戏元数据发生意外变化',
    'Stored encoding check failed': '不压缩块编码校验失败',
    'No save file found': '未找到存档文件',
    'Select save file number (q to cancel): ': '请选择存档文件编号（输入 q 取消）：',
    'Cancelled or invalid selection': '已取消或选择无效',
    'Python 3.9 or newer required': '需要 Python 3.9 或更高版本',
    '64-bit CPython on Windows required': '需要 Windows 上的 64 位 CPython',
    'Put tool folder beside ProjectPBZ, or pass --game-dir': '请将工具目录放在 ProjectPBZ 同级，或使用 --game-dir 指定游戏目录',
    'Unsupported save format': '不支持的存档格式',
    'Authenticated game executable:': '已认证游戏程序：',
    'Could not authenticate a key from platform/*/PBZ.exe': '无法从 platform/*/PBZ.exe 获取通过认证的密钥',
    'Save:': '存档文件：',
    'No.  Slot             Date                     Map                           Status': '编号  内部槽位         保存时间                 地图                          检查结果',
    'NOT ELIGIBLE: ': '不可修复：',
    'ELIGIBLE': '可修复',
    'Unknown slot name': '未知的内部槽位名称',
    'Please select another slot.': '请重新选择存档。',
    'Invalid slot number.': '存档编号无效。',
    'Select slot number (q to cancel): ': '请选择槽位编号（输入 q 取消）：',
    'Refusing repair: ': '拒绝修复：',
    'Selected:': '已选择：',
    'Reset Yubi encounter, restore Bi Taotao, restart BaiShanMiWen branch 2.': '将重置玉璧战斗、恢复毕桃桃，并将白山秘闻恢复到分支 2 进行中。',
    'Inventory, save timestamp, other quests and other slots will be preserved.': '物品栏、保存时间、其他任务和其他槽位均保留。',
    'Type Y to generate an independent candidate: ': '输入 Y 确认生成独立修复文件：',
    'No repairable slots found.': '未找到可修复的存档。',
    'Cancelled': '已取消',
    'Slot list changed': '校验失败：槽位列表发生变化',
    'Verification mismatch: ': '回读校验不一致：',
    'Input save changed while working; restart the tool': '处理过程中原存档被其他程序修改，请重新运行工具',
    'Disk verification failed': '文件写入后校验失败',
    'Verified output:': '已验证的输出目录：',
    'Quit game before replacement. Load the selected MANUAL slot, not Continue.': '替换前请退出游戏。进入游戏后手动载入所选存档，不要选择“继续游戏”。',
    'The input file has NOT been replaced. In-game validation is required.': '原存档未被替换。仍需进入游戏验证修复效果。',
    'Stopped:': '已停止：',
}


def translate(message):
    if not CHINESE or not isinstance(message, str):
        return message
    for english in sorted(TRANSLATIONS, key=len, reverse=True):
        message = message.replace(english, TRANSLATIONS[english])
    return message


def print(*values, **kwargs):
    builtins.print(*(translate(value) for value in values), **kwargs)


def input(prompt=''):
    return builtins.input(translate(prompt))


class LocalizedParser(argparse.ArgumentParser):
    def _print_message(self, message, file=None):
        super()._print_message(translate(message), file)


QUEST = '/Game/PBZstory/PBZQuest/Simple/BaiShanMiWen.BaiShanMiWen_C'
PREFIX = 'PBZ_Zhengdaodaying_WP'
FLOW = PREFIX + '-BP_FlowActor_C_UAID_E89C25A754346F6602_1373056726'
NPC = PREFIX + '-BP_NPCSpawner_C_UAID_60CF84DCBBBEC5AE02_1706554590'
BOSS = PREFIX + '-BP_AISpawner_C_UAID_E89C25A75434736602_1397830835'
SPAWNER = BOSS.replace('_WP-', '_WP')
YUBI = 'BP_Monster_YuBi'
FAIL_TAGS = ['bsmw.\u5251\u5076.\u6b7b\u4ea1\u65e0\u4efb\u52a1',
             'zddy.\u5251\u5076\u7389\u74a7.\u51fb\u6740\u6210\u5c31\u8ba1\u6570',
             'bsmw.\u6bd5\u6843\u6843.\u63d0\u524d\u6b7b\u4ea1',
             'ljc.\u6821\u573a\u94a5\u5319.\u542f\u7528']
PIPA_TAGS = ['quest.\u5e7b\u672f\u7435\u7436.\u6536\u96c6\u80cc\u677f',
             'quest.\u5e7b\u672f\u7435\u7436.\u6536\u96c6\u6240\u6709']
NPC_TAG = 'zddy.\u6bd5\u6843\u6843.\u89c1\u5230\u8089\u8eab'
DEATH_TAG = 'bsmw.\u5251\u5076.\u6b7b\u4ea1'
NODES = [
    PREFIX + '-StaticMeshActor_UAID_74563CC7972404CB02_1398951452_A0A8966946C2A61101B9649C10CF7913',
    PREFIX + '-BP_FlowActor_C_UAID_E89C25A754346F6602_1373057727_46E13E4846944EF5D6B9F5B0ED10D424',
    SPAWNER + '_A7EE30DC4A1011D9B05C4994D98541FF',
    '14B859874312EC077D86BFB0D9732C36', 'F277FABD461E495565CFC99D682A758E',
    '3D5708B44245AA340F68739387DB5A13',
    PREFIX + '-BP_Rubbish_C_UAID_E89C25A7512034D802_1103117049_460472FE46235EF3395595B02E59A982',
    FLOW + '_FF872DEF4F8B6638BA5E2BB8B1CC01D6',
]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def open_block(block, key):
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    require(len(block) >= 36 and block[:8] == b'PBZS\x01\x01\x00\x00', 'Invalid block header')
    return AESGCM(key).decrypt(block[8:20], block[36:] + block[20:36], None)


def seal(payload, key):
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    nonce = os.urandom(12)
    ciphertext = AESGCM(key).encrypt(nonce, payload, None)
    return b'PBZS\x01\x01\x00\x00' + nonce + ciphertext[-16:] + ciphertext[:-16]


def find_key(executable, directory):
    anchor = 'sealed but block is PLAINTEXT'.encode('utf-16le')
    tail = b''
    with executable.open('rb') as stream:
        while True:
            chunk = stream.read(8 * 1024 * 1024)
            if not chunk:
                break
            block = tail + chunk
            position = block.find(anchor)
            while position >= 0:
                end = position + len(anchor)
                for padding in range(16):
                    material = block[end + padding:end + padding + 64]
                    if len(material) != 64:
                        continue
                    key = bytes(left ^ right for left, right in zip(material[:32], material[32:]))
                    try:
                        open_block(directory, key)
                        return key
                    except Exception:
                        pass
                position = block.find(anchor, position + 1)
            tail = block[-(len(anchor) + 80):]
    raise ValueError('No authenticated key found in ' + str(executable))


class Codec:
    def __init__(self, path):
        self.library = ctypes.CDLL(str(path.resolve()))
        self.decode = self.library.OodleLZ_Decompress
        self.decode.restype = ctypes.c_ssize_t
        self.decode.argtypes = [ctypes.c_char_p, ctypes.c_ssize_t, ctypes.c_void_p, ctypes.c_ssize_t,
                                ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_void_p,
                                ctypes.c_ssize_t, ctypes.c_void_p, ctypes.c_void_p,
                                ctypes.c_void_p, ctypes.c_ssize_t, ctypes.c_int]

    def decompress(self, payload, size):
        require(0 <= size <= 256 * 1024 * 1024, 'Slot exceeds safety size limit')
        output = ctypes.create_string_buffer(size)
        actual = self.decode(payload, len(payload), output, size, 1, 0, 0,
                             None, 0, None, None, None, 0, 3)
        require(actual == size, 'Oodle decompression failed')
        return output.raw


def decode(data, key, codec):
    require(data[:6] == b'PBZS\x03\x01', 'Only PBZS v3 flags=1 supported')
    count, size = struct.unpack_from('<HI', data, 6)
    directory = open_block(data[12:12 + size], key)
    require(directory[:12] == data[:12], 'Directory/header mismatch')
    records = []
    names = set()
    position, expected = 12, 0
    for index in range(count):
        length = struct.unpack_from('<H', directory, position)[0]
        position += 2
        name = directory[position:position + length].decode('utf-8')
        position += length
        algorithm, flag, raw_size, offset, block_size = struct.unpack_from('<BBIII', directory, position)
        position += 14
        require(name not in names and offset == expected, 'Invalid slot table')
        names.add(name)
        expected += block_size
        start = 12 + size + offset
        block = data[start:start + block_size]
        payload = open_block(block, key)
        if algorithm == 2:
            raw = codec.decompress(payload, raw_size)
        elif algorithm == 1:
            raw = zlib.decompress(payload)
        elif algorithm == 0:
            raw = payload
        else:
            raise ValueError('Unsupported compression algorithm')
        require(len(raw) == raw_size, 'Slot size mismatch')
        records.append(dict(name=name, algorithm=algorithm, flag=flag, raw=raw,
                            document=json.loads(raw), block=block))
    require(position == len(directory) and 12 + size + expected == len(data), 'Invalid directory tiling')
    return records


def quest_entry(document):
    entries = [entry for entry in document['Narrative']['NarrativeSavedQuests'] if entry['QuestClass'] == QUEST]
    require(len(entries) == 1, 'Expected exactly one BaiShanMiWen quest')
    return entries[0]


def diagnose(document):
    errors = []
    try:
        quest = quest_entry(document)
        events = document['EventPipeline']
        if YUBI not in document['BossRecord'] and quest['QuestCompletion'] == 'EQuestCompletion::QC_Started':
            return ['Not the supported failed state']
        checks = [
            (quest['QuestCompletion'] == 'EQuestCompletion::QC_Failed', 'Quest is not failed'),
            (quest['CompletedBranches'] == ['S1'], 'Unexpected completed quest branches'),
            ([(branch['BranchID'], branch['BranchType']) for branch in quest['QuestBranches']] ==
             [('1', 'EBranchType::BranchActivating'), ('2', 'EBranchType::None'),
              ('PBZQuestBranch_4', 'EBranchType::None'), ('3', 'EBranchType::None'),
              ('S1', 'EBranchType::BranchCompleted')], 'Unexpected quest branch structure'),
            (quest.get('ReachedStateNames') == [], 'Unexpected quest state machine nodes'),
            (set(events['ComponentInfoJson'][FLOW]['EventTag']) == set(FAIL_TAGS + PIPA_TAGS), 'Shared flow actor tags differ'),
            (events['ComponentInfoJson'][NPC] == {'EventTag': [NPC_TAG]}, 'NPC event data differs'),
            (events['ComponentInfoJson'][BOSS] == {'EventTag': []}, 'Boss component differs'),
            (events['ComponentsOwnerActorInfo'][NPC]['IdleType'] == 'Dead', 'NPC is not in dead state'),
            (events['ComponentsOwnerActorInfo'][NPC].get('RelatedSeqName') == '', 'Unexpected NPC sequence'),
            (document['AISystem']['SpawnerSaveData'][SPAWNER] == {}, 'Boss spawner data differs'),
            (all(events['ExecuteNodeGuid'].get(node) is True for node in NODES), 'Required battle/failure node absent'),
            (set(FAIL_TAGS + [NPC_TAG, DEATH_TAG]).issubset(events['GlobalTags']), 'Required global tag absent'),
            (set(key for key in events['ExecuteNodeGuid'] if key.startswith(FLOW + '_')) == {NODES[-1]}, 'Unknown shared flow node'),
        ]
        boss_record = document['BossRecord'][YUBI]
        cycle = document['PBZGameSystem'].get('CycleCount', 0)
        difficulty = document['PBZGameSystem']['DifficultModeByte']
        expected_key = '{}_{}'.format(cycle, difficulty)
        checks.append((cycle == 0 and difficulty == 2, 'Only verified cycle 0 / difficulty 2 supported'))
        checks.append((boss_record['ClassPath'] == '/PBZCombatAsset/ActorData/Mobs/YuBi/BP_Monster_YuBi.BP_Monster_YuBi_C', 'Boss class path differs'))
        checks.append((set(boss_record['Records']) == {expected_key}, 'Unexpected boss record cycles/difficulties'))
        record = boss_record['Records'][expected_key]
        checks.append((record.get('KillCount') == 1 and record.get('AttemptCount') == 1 and
                       isinstance(record.get('BestTimeMs'), int) and record['BestTimeMs'] > 0,
                       'Boss attempt/kill structure differs'))
        errors.extend(message for valid, message in checks if not valid)
    except (KeyError, TypeError, ValueError) as error:
        errors.append('Missing or invalid required field: ' + str(error))
    return errors


def repair(document):
    require(not diagnose(document), 'Selected slot is not eligible')
    result = copy.deepcopy(document)
    events = result['EventPipeline']
    del result['BossRecord'][YUBI]
    del result['AISystem']['SpawnerSaveData'][SPAWNER]
    for section in ['ComponentInfoJson', 'ComponentsOwnerActorInfo']:
        del events[section][BOSS]
    events['ComponentInfoJson'][FLOW]['EventTag'] = [tag for tag in events['ComponentInfoJson'][FLOW]['EventTag'] if tag not in FAIL_TAGS]
    events['ComponentInfoJson'][NPC] = {'EventTag': []}
    owner = events['ComponentsOwnerActorInfo'][NPC]
    owner['IdleType'] = 'Crouch'
    owner['OwnerTransform'] = {'Location': {'X': 56130.6112, 'Y': 68054.3098, 'Z': 14130.7888},
                               'Rotation': {'Yaw': 0, 'Pitch': 0, 'Roll': 0}}
    remove_tags = set(FAIL_TAGS + [NPC_TAG, DEATH_TAG])
    events['GlobalTags'] = [tag for tag in events['GlobalTags'] if tag not in remove_tags]
    for node in NODES:
        del events['ExecuteNodeGuid'][node]
    quest = quest_entry(result)
    quest['QuestCompletion'] = 'EQuestCompletion::QC_Started'
    quest['CompletedBranches'] = ['S1', '1']
    for branch in quest['QuestBranches']:
        if branch['BranchID'] == '1':
            branch['BranchType'] = 'EBranchType::BranchCompleted'
        elif branch['BranchID'] == '2':
            branch['BranchType'] = 'EBranchType::BranchActivating'
        if branch['BranchID'] in ['1', '2']:
            branch['DirtyTime'] = document['PBZGameSystem']['DateTimeString']
    require(result['Inventory'] == document['Inventory'], 'Inventory changed unexpectedly')
    require(result['PBZGameSystem'] == document['PBZGameSystem'], 'Game metadata changed unexpectedly')
    return result


def encode(records, selected, replacement, key, codec):
    blocks, entries = [], []
    offset = 0
    for record in records:
        size = len(record['raw'])
        algorithm = record['algorithm']
        if record['name'] == selected:
            payload = b''.join(b'\xcc\x06' + replacement[position:position + 0x40000]
                               for position in range(0, len(replacement), 0x40000))
            require(codec.decompress(payload, len(replacement)) == replacement, 'Stored encoding check failed')
            block, size, algorithm = seal(payload, key), len(replacement), 2
        else:
            block = record['block']
        name = record['name'].encode('utf-8')
        entries.append(struct.pack('<H', len(name)) + name + struct.pack('<BBIII', algorithm, record['flag'], size, offset, len(block)))
        blocks.append(block)
        offset += len(block)
    header = b'PBZS\x03\x01' + struct.pack('<HI', len(records), 48 + sum(map(len, entries)))
    return header + seal(header + b''.join(entries), key) + b''.join(blocks)


def changes(before, after, path=''):
    if before == after:
        return []
    if isinstance(before, dict) and isinstance(after, dict):
        output = []
        for key in sorted(before.keys() | after.keys()):
            if key in before and key in after:
                output.extend(changes(before[key], after[key], path + '/' + key))
            else:
                output.append(dict(path=path + '/' + key, before=before.get(key), after=after.get(key)))
        return output
    if isinstance(before, list) and isinstance(after, list):
        if all(isinstance(item, str) for item in before + after):
            return [dict(path=path, removed=[item for item in before if item not in after], added=[item for item in after if item not in before])]
    return [dict(path=path, before=before, after=after)]


def choose(items, label):
    require(bool(items), 'No ' + label + ' found')
    if len(items) == 1:
        return items[0]
    for index, item in enumerate(items, 1):
        print('{}: {}'.format(index, item))
    answer = input('Select {} number (q to cancel): '.format(label)).strip()
    require(answer.isdigit() and 1 <= int(answer) <= len(items), 'Cancelled or invalid selection')
    return items[int(answer) - 1]


def status_summary(errors):
    if not errors:
        return 'ELIGIBLE'
    if errors[0] == 'Quest is not failed':
        return '任务已完成' if CHINESE else 'Quest completed'
    return 'NOT ELIGIBLE: ' + errors[0]


def main():
    parser = LocalizedParser(description='Repair the verified Yubi / BaiShanMiWen failure route. Never overwrites input.')
    parser.add_argument('--game-dir', type=Path)
    parser.add_argument('--save', type=Path)
    parser.add_argument('--slot')
    parser.add_argument('--output', type=Path)
    parser.add_argument('--check', action='store_true', help='Read-only inspection, no output files')
    args = parser.parse_args()
    print()
    print('============================================================')
    print('Phantom Blade Zero - BaiShanMiWen Repair')
    print('============================================================')
    print()
    require(sys.version_info >= (3, 9), 'Python 3.9 or newer required')
    require(os.name == 'nt' and struct.calcsize('P') == 8 and platform.python_implementation() == 'CPython', '64-bit CPython on Windows required')
    home = Path(__file__).resolve().parent
    game = (args.game_dir or home.parent).resolve()
    require((game / 'ProjectPBZ').is_dir(), 'Put tool folder beside ProjectPBZ, or pass --game-dir')
    save = args.save or choose(sorted((game / 'ProjectPBZ/Saved/SaveGames').glob('*/*/PBZSaveGame.sav')), 'save file')
    save = save.resolve()
    source = save.read_bytes()
    require(source[:6] == b'PBZS\x03\x01', 'Unsupported save format')
    directory_size = struct.unpack_from('<I', source, 8)[0]
    key = None
    for executable in sorted((game / 'platform').glob('*/PBZ.exe')):
        try:
            key = find_key(executable, source[12:12 + directory_size])
            print('Authenticated game executable:', executable)
            break
        except ValueError:
            continue
    require(key is not None, 'Could not authenticate a key from platform/*/PBZ.exe')
    codec = Codec(home / 'bin/oodle-data-shared.dll')
    records = decode(source, key, codec)
    slots = []
    for record in records:
        if not record['name'].startswith('__'):
            record['errors'] = diagnose(record['document'])
            if not record['errors']:
                slots.append(record)
    print('Save:', save)
    print()
    if not slots:
        print('No repairable slots found.')
        return
    print('No.  Slot             Date                     Map                           Status')
    for index, record in enumerate(slots, 1):
        meta = record['document'].get('PBZGameSystem', {})
        print('{:>3}  {:16} {:24} {:29} {}'.format(index, record['name'], meta.get('DateTimeString', '?'), meta.get('CurrentLevelName', '?'), status_summary(record['errors'])))
    print()
    if args.check:
        return
    requested_slot = args.slot or (slots[0]['name'] if len(slots) == 1 else None)
    while True:
        if requested_slot:
            selected = next((record for record in slots if record['name'] == requested_slot), None)
            requested_slot = None
            if selected is None:
                print('Unknown slot name', 'Please select another slot.')
                if len(slots) == 1:
                    requested_slot = slots[0]['name']
                continue
        else:
            answer = input('Select slot number (q to cancel): ').strip()
            require(answer.lower() != 'q', 'Cancelled')
            if not (answer.isdigit() and 1 <= int(answer) <= len(slots)):
                print('Invalid slot number.', 'Please select another slot.')
                continue
            selected = slots[int(answer) - 1]
        if selected['errors']:
            print(status_summary(selected['errors']), 'Please select another slot.')
            continue
        break
    patched = repair(selected['document'])
    delta = changes(selected['document'], patched)
    print()
    print('Selected:', selected['name'], selected['document']['PBZGameSystem']['DateTimeString'])
    print('Reset Yubi encounter, restore Bi Taotao, restart BaiShanMiWen branch 2.')
    print('Inventory, save timestamp, other quests and other slots will be preserved.')
    print()
    require(input('Type Y to generate an independent candidate: ').strip().upper() == 'Y', 'Cancelled')
    print()
    raw = json.dumps(patched, ensure_ascii=False, separators=(',', ':'), allow_nan=False).encode('utf-8')
    result = encode(records, selected['name'], raw, key, codec)
    verified = decode(result, key, codec)
    require([record['name'] for record in verified] == [record['name'] for record in records], 'Slot list changed')
    for before, after in zip(records, verified):
        expected = raw if before['name'] == selected['name'] else before['raw']
        require(after['raw'] == expected, 'Verification mismatch: ' + before['name'])
    require(save.read_bytes() == source, 'Input save changed while working; restart the tool')
    output = (args.output or home / 'output').resolve()
    require(all(not (output / name).exists() for name in
                ['PBZSaveGame.before-repair.sav', 'PBZSaveGame.sav', 'report.json']),
            '输出目录已有同名文件，请先移走旧结果。' if CHINESE else
            'Output files already exist; move previous results before retrying.')
    output.mkdir(parents=True, exist_ok=True)
    (output / 'PBZSaveGame.before-repair.sav').write_bytes(source)
    (output / 'PBZSaveGame.sav').write_bytes(result)
    require((output / 'PBZSaveGame.sav').read_bytes() == result, 'Disk verification failed')
    report = dict(slot=selected['name'], date=selected['document']['PBZGameSystem']['DateTimeString'],
                  source_sha256=hashlib.sha256(source).hexdigest(), output_sha256=hashlib.sha256(result).hexdigest(),
                  verified_slots=len(records), unchanged_slots=len(records) - 1,
                  input_untouched=True, game_validation_required=True, changes=delta)
    (output / 'report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print('Verified output:', output)
    print()
    print('Quit game before replacement. Load the selected MANUAL slot, not Continue.')
    print('The input file has NOT been replaced. In-game validation is required.')
    print()


if __name__ == '__main__':
    try:
        main()
    except (Exception, KeyboardInterrupt) as error:
        print('Stopped:', str(error), file=sys.stderr)
        sys.exit(1)