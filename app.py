import streamlit as st
import requests

st.set_page_config(
    page_title = "Predictive Maintenance Dashboard",
    layout = "wide",
    initial_sidebar_state = "expanded"
)

st.markdown("""
    <style>
    div[data-testid="stMetricBackground"] {
        background-color : #f8f9fa;
        padding : 15px;
        border-radius : 10px;
        border : 1px solid #e9ecef;
    }
    .status-card {
        padding : 20px;
        border-radius : 10px;
        background-color : #f1f3f5;
        border-left : 5px solid #1c7ed6;
        margin-bottom : 15px;
    }
    </style>
""", unsafe_allow_html = True)

N8N_WEBHOOK_URL = "https://ryanleong.app.n8n.cloud/webhook/predict-maintenance"

with st.sidebar:
    st.header("Telemetry Controls")
    st.write("Adjust the live edge-sensor parameters below:")
    st.divider()
    
    machine_type = st.selectbox("Machine Class / Type", ["L", "M", "H"], help = "L = Low Quality, M = Medium Quality, H = High Quality")
    air_temp = st.number_input("Air Temperature (K)", 290.0, 310.0, 302.5, step = 0.1)
    process_temp = st.number_input("Process Temperature (K)", 300.0, 320.0, 302.9, step = 0.1)
    speed = st.number_input("Rotational Speed (rpm)", 1000, 3000, 1350, step = 50)
    torque = st.number_input("Torque (Nm)", 0.0, 80.0, 51.0, step = 0.5)
    wear = st.number_input("Tool Wear (min)", 0, 260, 100, step = 5)
    
    st.divider()
    submit_btn = st.button("Execute Workflow Pipeline", use_container_width = True, type = "primary")


st.title("SMART MANUFACTURING EXECUTION SYSTEM")
st.subheader("Autonomous Agentic Failure Classification & Remediation")


[tab_analysis] = st.tabs(["Live Analysis"])

with tab_analysis:
    if submit_btn:
        payload = {
            "Type": machine_type, 
            "Air_temperature": air_temp,
            "Process_temperature": process_temp, 
            "Rotational_speed": speed,
            "Torque": torque, 
            "Tool_wear": wear
        }

        with st.spinner("Executing n8n end-to-end automation layers..."):
            try:
                response = requests.post(N8N_WEBHOOK_URL, json  =payload, timeout=60)
                response.raise_for_status() 
                d = response.json()
                
                
                st.success("Workflow executed successfully! Telemetry processed and logged.")
                
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric(label = "Predicted State / Failure Type", value = d.get("predicted_failure_type", "Unknown"))
                with col2:
                    conf = d.get("confidence", 0)
                    st.metric(label = "Model Confidence", value = f"{conf * 100:.2f}%")
                with col3:
                    st.metric(label = "Urgency Level", value = d.get("urgency_tier", "N/A"))
                
                st.divider()
                
                
                col_action, col_alert = st.columns([1, 1])
                
                with col_action:
                    st.markdown("### Prescriptive Action Strategy")
                    st.info(d.get("recommended_action", "No explicit recommendation returned."))
                    
                with col_alert:
                    st.markdown("### Broadcasted Alert Message")
                    st.text_area(
                        label = "Dispatched to Google Sheets / PIC Notification Channel:", 
                        value = d.get("alert_message", ""), 
                        height = 120, 
                        disabled = True
                    )
                    
            
            except requests.exceptions.HTTPError:
                st.error(f"🛑 n8n Automation Error: The gateway returned status code {response.status_code}.")
                st.warning("Your FastAPI server or n8n node may have timed out. Ensure 'Retry on Failure' is active in n8n.")
            except requests.exceptions.JSONDecodeError:
                st.error("🛑 Format Parsing Error: Received an invalid non-JSON format string from n8n.")
                with st.expander("Inspect Raw Gateway Error Message"):
                    st.code(response.text[:1000])
            except requests.exceptions.RequestException as e:
                st.error(f"🛑 Connection Failed: {e}")
    else:
        
        st.info("💡 Adjust the simulated IoT features in the left sidebar and trigger the system pipeline to fetch real-time intelligence.")
