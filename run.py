from app import create_app, db

app = create_app()


if __name__ == '__main__':
        
    # 运行开发服务器
    print("🚀 Starting Flask development server...")
    print("🌐 Open http://localhost:5000 in your browser")
    app.run(debug=True, host='0.0.0.0', port=5000)