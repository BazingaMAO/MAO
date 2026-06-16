// 已申请列表数据 - 支持稿件维度审核状态
        const appliedData = [
            {
                id: 'app1',
                title: '未来都市科幻系列',
                thumb: '#e3e5e7',
                emoji: '🎬',
                oid: '123456789',
                coopType: '独家',
                updateStatus: '连载中',
                applyDate: '2026-03-20',
                status: 'mixed',
                videos: [
                    { title: '第一集：黎明前的黑暗', bv: 'BV1xx411c7mD', status: 'approved', rejectReason: '' },
                    { title: '第二集：城市觉醒', bv: 'BV1xx411c7mE', status: 'approved', rejectReason: '' },
                    { title: '第三集：新的开始', bv: 'BV1xx411c7mF', status: 'pending', rejectReason: '' }
                ]
            },
            {
                id: 'app2',
                title: '治愈系小猫系列',
                thumb: '#e3e5e7',
                emoji: '🎨',
                oid: '987654321',
                coopType: '首发30天',
                updateStatus: '连载中',
                applyDate: '2026-03-18',
                status: 'approved',
                videos: [
                    { title: '第一集：遇见小猫', bv: 'BV2yy411c7mD', status: 'approved', rejectReason: '' },
                    { title: '第二集：奇幻森林', bv: 'BV2yy411c7mE', status: 'approved', rejectReason: '' },
                    { title: '第三集：回家的路', bv: 'BV2yy411c7mF', status: 'approved', rejectReason: '' }
                ]
            },
            {
                id: 'app3',
                title: '古风武侠系列',
                thumb: '#e3e5e7',
                emoji: '🌊',
                oid: '456789123',
                coopType: '非独家',
                updateStatus: '已完结',
                applyDate: '2026-03-15',
                status: 'rejected',
                videos: [
                    { title: '第一集：初入江湖', bv: 'BV3zz411c7mD', status: 'rejected', rejectReason: '制作粗糙，画面质量不符合激励计划要求' },
                    { title: '第二集：剑意初成', bv: 'BV3zz411c7mE', status: 'rejected', rejectReason: '制作粗糙，画面质量不符合激励计划要求' },
                    { title: '第三集：侠义心肠', bv: 'BV3zz411c7mF', status: 'rejected', rejectReason: '制作粗糙，画面质量不符合激励计划要求' }
                ]
            },
            {
                id: 'app4',
                title: 'AI动画：梦境中的童话世界',
                thumb: '#e3e5e7',
                emoji: '🌙',
                oid: '789123456',
                coopType: '独家',
                updateStatus: '连载中',
                applyDate: '2026-03-10',
                status: 'mixed',
                videos: [
                    { title: '第一集：梦境入口', bv: 'BV4aa411c7mD', status: 'approved', rejectReason: '' },
                    { title: '第二集：魔法城堡', bv: 'BV4aa411c7mE', status: 'rejected', rejectReason: '叙事逻辑存在硬伤，剧情推进不自然' },
                    { title: '第三集：公主与龙', bv: 'BV4aa411c7mF', status: 'pending', rejectReason: '' }
                ]
            }
        ];