from flask import Flask, render_template, request, jsonify, Response, stream_with_context
from flask_cors import CORS
import sys
import os
import json
import threading
import time
from datetime import datetime
import uuid

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.orchestrator import AgentOrchestrator
from core.context import TaskContext

app = Flask(__name__, template_folder='.', static_folder='.')
CORS(app)

# 存储任务状态
tasks = {}
orchestrator = AgentOrchestrator()

# 进度回调函数
def progress_callback(task_id, stage, message):
    """进度回调"""
    if task_id in tasks:
        if 'progress' not in tasks[task_id]:
            tasks[task_id]['progress'] = []
        tasks[task_id]['progress'].append({
            'stage': stage,
            'message': message,
            'timestamp': datetime.now().isoformat()
        })
        tasks[task_id]['current_stage'] = stage


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/run', methods=['POST'])
def run_pipeline():
    try:
        data = request.json
        requirement = data.get('requirement', '').strip()
        
        if not requirement:
            return jsonify({'error': '需求不能为空'}), 400
        
        task_id = f"task_{uuid.uuid4().hex[:8]}_{int(time.time())}"
        
        # 初始化任务状态
        tasks[task_id] = {
            'status': 'running',
            'current_stage': 'pending',
            'progress': [],
            'requirement': requirement,
            'created_at': datetime.now().isoformat()
        }
        
        def run_task():
            try:
                progress_callback(task_id, 'requirement', '开始需求分析...')
                
                # 执行需求分析
                req_agent = orchestrator.agents["requirement"]
                req_result = req_agent.execute(TaskContext(
                    task_id=task_id,
                    user_requirement=requirement
                ))
                progress_callback(task_id, 'requirement', '需求分析完成')
                
                # 创建完整上下文
                context = TaskContext(
                    task_id=task_id,
                    user_requirement=requirement
                )
                context.update_stage('requirement', req_result)
                
                # 执行架构设计
                progress_callback(task_id, 'architecture', '开始架构设计...')
                arch_result = orchestrator.agents["architecture"].execute(context)
                context.update_stage('architecture', arch_result)
                progress_callback(task_id, 'architecture', '架构设计完成')
                
                # 执行代码生成
                progress_callback(task_id, 'code', '开始代码生成...')
                code_result = orchestrator.agents["code"].execute(context)
                context.update_stage('code', code_result)
                progress_callback(task_id, 'code', f'代码生成完成，共 {len(code_result)} 个文件')
                
                # 执行代码审查
                progress_callback(task_id, 'review', '开始代码审查...')
                review_result = orchestrator.agents["review"].execute(context)
                context.update_stage('review', review_result)
                
                if review_result.get('passed', False):
                    progress_callback(task_id, 'review', f'代码审查通过，评分: {review_result.get("overall_score", 0)}/10')
                else:
                    progress_callback(task_id, 'review', f'代码审查未通过，尝试修复...')
                    # 尝试修复
                    retry_count = 0
                    max_retries = 2
                    while not review_result.get('passed', False) and retry_count < max_retries:
                        retry_count += 1
                        progress_callback(task_id, 'review', f'第 {retry_count} 次修复尝试...')
                        code_result = orchestrator.agents["code"].execute(context)
                        context.update_stage('code', code_result)
                        review_result = orchestrator.agents["review"].execute(context)
                        context.update_stage('review', review_result)
                    
                    if review_result.get('passed', False):
                        progress_callback(task_id, 'review', f'修复成功，评分: {review_result.get("overall_score", 0)}/10')
                    else:
                        progress_callback(task_id, 'review', f'修复失败，继续测试')
                
                # 执行测试验证
                progress_callback(task_id, 'test', '开始测试验证...')
                test_result = orchestrator.agents["test"].execute(context)
                context.update_stage('test', test_result)
                
                exec_result = test_result.get('execution_result', {})
                progress_callback(task_id, 'test', f'测试完成: {exec_result.get("passed", 0)}/{exec_result.get("total", 0)} 通过，覆盖率 {exec_result.get("coverage", 0)}%')
                
                # 更新任务状态
                tasks[task_id] = {
                    'status': 'completed',
                    'current_stage': 'done',
                    'context': context.to_dict(),
                    'progress': tasks[task_id].get('progress', []),
                    'requirement': requirement,
                    'created_at': datetime.now().isoformat()
                }
                
            except Exception as e:
                tasks[task_id] = {
                    'status': 'error',
                    'error': str(e),
                    'progress': tasks[task_id].get('progress', []) + [{'stage': 'error', 'message': str(e)}],
                    'requirement': requirement,
                    'created_at': datetime.now().isoformat()
                }
        
        thread = threading.Thread(target=run_task)
        thread.start()
        
        return jsonify({
            'task_id': task_id,
            'status': 'running',
            'message': '任务已启动'
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/status/<task_id>')
def get_status(task_id):
    task = tasks.get(task_id, {})
    return jsonify(task)


@app.route('/api/result/<task_id>')
def get_result(task_id):
    task = tasks.get(task_id, {})
    if task.get('status') == 'completed':
        return jsonify(task['context'])
    return jsonify({'error': '任务未完成或不存在'}), 404


@app.route('/api/tasks')
def get_tasks():
    """获取所有任务列表"""
    task_list = []
    for task_id, task in tasks.items():
        task_list.append({
            'task_id': task_id,
            'status': task.get('status'),
            'requirement': task.get('requirement', '')[:50] + '...' if len(task.get('requirement', '')) > 50 else task.get('requirement', ''),
            'created_at': task.get('created_at'),
            'current_stage': task.get('current_stage')
        })
    return jsonify({'tasks': sorted(task_list, key=lambda x: x['created_at'], reverse=True)})


@app.route('/api/task/<task_id>')
def get_task(task_id):
    """获取单个任务详情"""
    task = tasks.get(task_id)
    if not task:
        return jsonify({'error': '任务不存在'}), 404
    return jsonify(task)


@app.route('/api/delete/<task_id>')
def delete_task(task_id):
    """删除任务"""
    if task_id in tasks:
        del tasks[task_id]
        return jsonify({'message': '任务已删除'})
    return jsonify({'error': '任务不存在'}), 404


@app.route('/api/stream/<task_id>')
def stream_progress(task_id):
    """流式传输任务进度"""
    def generate():
        last_progress_len = 0
        
        while True:
            if task_id not in tasks:
                yield f"data: {json.dumps({'status': 'error', 'message': '任务不存在'})}\n\n"
                break
            
            task = tasks[task_id]
            progress = task.get('progress', [])
            
            if len(progress) > last_progress_len:
                new_items = progress[last_progress_len:]
                last_progress_len = len(progress)
                
                for item in new_items:
                    yield f"data: {json.dumps(item)}\n\n"
            
            if task.get('status') in ['completed', 'error']:
                yield f"data: {json.dumps({'status': task['status'], 'message': '任务结束'})}\n\n"
                break
            
            time.sleep(0.5)
    
    return Response(stream_with_context(generate()), mimetype='text/event-stream')


@app.route('/api/health')
def health_check():
    """健康检查"""
    return jsonify({'status': 'healthy', 'timestamp': datetime.now().isoformat()})


if __name__ == '__main__':
    app.run(debug=True, port=5000)
