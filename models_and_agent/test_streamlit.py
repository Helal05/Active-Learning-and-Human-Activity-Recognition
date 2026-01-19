import streamlit as st

st.set_page_config(page_title="Test", layout="wide")
st.title("TEST STREAMLIT")

st.write("لو شايفة الرسالة دي يبقى Streamlit شغال")

if st.button("اضغطي هنا"):
    st.success("الزر اشتغل ✔")
