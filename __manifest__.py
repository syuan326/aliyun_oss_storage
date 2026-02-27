# -*- coding: utf-8 -*-
{
    'name': 'Aliyun OSS Attachment Storage',
    'version': '18.0.1.0.0',
    'category': 'Technical',
    'summary': '将附件默认上传至阿里云 OSS 存储',
    'author': 'Syuan',
    'depends': ['base', 'mail'],
    'external_dependencies': {
        'python': ['oss2'],
    },
    'data': [
        'security/ir.model.access.csv',
        'views/oss_config_view.xml',
    ],
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}