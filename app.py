import streamlit as st
import os
from cloud_core import CloudConverter, get_supported_formats

# Page Config
st.set_page_config(
    page_title="云端万能转换器",
    page_icon="☁️",
    layout="centered"
)

# Apply custom style
st.markdown("""
<style>
    .main-header {
        text-align: center;
        color: #2D3748;
    }
    .stButton>button {
        width: 100%;
        background-color: #3182CE;
        color: white;
        height: 50px;
        font-size: 18px;
    }
    .success-box {
        padding: 20px;
        border-radius: 10px;
        background-color: #C6F6D5;
        border: 1px solid #68D391;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

# Helper: Session State for API Key
if 'api_secret' not in st.session_state:
    st.session_state.api_secret = os.getenv("CONVERT_API_SECRET", "")

def main():
    st.markdown("<h1 class='main-header'>☁️ 云端万能格式转换器</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: #718096;'>零本地依赖 · 秒级转换 · 200+格式支持</p>", unsafe_allow_html=True)
    st.markdown("---")

    # Sidebar: Configuration
    with st.sidebar:
        st.header("⚙️ 设置")
        
        api_input = st.text_input(
            "ConvertAPI Secret", 
            value=st.session_state.api_secret,
            type="password",
            help="请前往 convertapi.com 免费申请"
        )
        
        if api_input:
            st.session_state.api_secret = api_input
            client = CloudConverter(api_input)
            info = client.get_user_info()
            if info:
                st.success("✅ 连接成功")
                seconds_left = info.get('SecondsLeft', 0)
                st.metric("剩余额度 (秒)", seconds_left)
            else:
                st.error("❌ 连接失败，请检查各 Key")
        
        st.markdown("---")
        st.markdown("### 📚 使用说明")
        st.info(
            "1. 输入 API Secret (首次使用需申请)\n"
            "2. 拖拽文件到右侧区域\n"
            "3. 选择目标格式\n"
            "4. 点击转换并下载"
        )

    # Main Area
    if not st.session_state.api_secret:
        st.warning("⚠️ 请先在左侧侧边栏设置 ConvertAPI Secret 才能开始使用。")
        st.markdown("[👉 点击这里免费注册获取 Key](https://www.convertapi.com/a/signin)")
        return

    uploaded_file = st.file_uploader("📂 请拖入文件 (支持文档/图片/音视频)", type=None)

    if uploaded_file:
        file_name = uploaded_file.name
        file_ext = file_name.split('.')[-1].lower()
        file_size_mb = uploaded_file.size / (1024 * 1024)

        # File Info Card
        col1, col2 = st.columns([1, 3])
        with col1:
            st.image("https://cdn-icons-png.flaticon.com/512/2965/2965335.png", width=60)
        with col2:
            st.markdown(f"**{file_name}**")
            st.caption(f"大小: {file_size_mb:.2f} MB | 格式: {file_ext.upper()}")

        # Target Format Selection
        st.subheader("🛠️ 转换选项")
        
        supported = get_supported_formats(file_ext)
        if not supported:
            # Fallback for unknown extensions
            target_format = st.text_input("未能自动识别推荐格式，请手动输入目标后缀 (如 pdf):")
        else:
            target_format = st.selectbox("选择目标格式:", supported)

        # Convert Action
        if st.button("🚀 开始转换"):
            if not target_format:
                st.error("请选择或输入目标格式")
            else:
                try:
                    client = CloudConverter(st.session_state.api_secret)
                    
                    with st.spinner("☁️ 正在上传并处理... (视文件大小可能需要几十秒)"):
                        # Convert
                        result_bytes, result_filename = client.convert(uploaded_file, file_ext, target_format)
                    
                    st.markdown("<div class='success-box'>🎉 转换成功！</div>", unsafe_allow_html=True)
                    st.write("") # Spacer

                    # Download Button
                    st.download_button(
                        label=f"⬇️ 下载结果 ({result_filename})",
                        data=result_bytes,
                        file_name=result_filename,
                        mime="application/octet-stream"
                    )

                except Exception as e:
                    st.error(f"❌ 转换失败: {str(e)}")

if __name__ == "__main__":
    main()
