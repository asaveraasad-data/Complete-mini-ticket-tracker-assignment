"""Streamlit frontend for the Mini Ticket Tracker."""
import os
from datetime import datetime

import httpx
import streamlit as st
from dotenv import load_dotenv

load_dotenv()
API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")
STATUSES = ["open", "in_progress", "done"]

st.set_page_config(page_title="Mini Ticket Tracker", page_icon="🎫", layout="centered")
st.title("🎫 Mini Task / Ticket Tracker")
st.caption("Create tickets, track progress, and manage priorities.")

with st.form("create_ticket"):
    st.subheader("Create a ticket")
    title = st.text_input("Title", placeholder="Prepare the project demo")
    description = st.text_area("Description", placeholder="Optional details")
    priority = st.selectbox("Priority", ["low", "medium", "high"], index=1)
    submitted = st.form_submit_button("Create ticket")
    if submitted:
        if not title.strip():
            st.error("Please enter a title.")
        else:
            try:
                response = httpx.post(
                    f"{API_URL}/tickets",
                    json={"title": title, "description": description, "priority": priority},
                    timeout=5,
                )
                if response.status_code == 201:
                    st.success("Ticket created!")
                    st.rerun()
                else:
                    st.error(f"API error ({response.status_code}): {response.text}")
            except httpx.HTTPError as exc:
                st.error(f"Could not connect to API: {exc}")

st.divider()
st.subheader("Tickets")
filter_priority = st.selectbox("Filter priority", ["all", "low", "medium", "high"])
filter_status = st.selectbox("Filter status", ["all", *STATUSES])
params = {}
if filter_priority != "all":
    params["priority"] = filter_priority
if filter_status != "all":
    params["status"] = filter_status

try:
    response = httpx.get(f"{API_URL}/tickets", params=params, timeout=5)
    response.raise_for_status()
    tickets = response.json()
except httpx.HTTPError as exc:
    st.warning(f"API unavailable ({API_URL}): {exc}")
    tickets = []

if not tickets:
    st.info("No tickets match. Create one above or change the filters.")
else:
    for ticket in tickets:
        with st.container(border=True):
            st.markdown(f"**#{ticket['id']} · {ticket['title']}**")
            st.write(ticket["description"] or "No description")
            st.write(f"Priority: **{ticket['priority']}** · Status: **{ticket['status']}**")
            try:
                created = datetime.fromisoformat(ticket["created_at"])
                st.caption(f"Created: {created.strftime('%d %b %Y, %I:%M %p UTC')}")
            except (ValueError, TypeError):
                st.caption(f"Created: {ticket['created_at']}")
            col1, col2 = st.columns([3, 1])
            with col1:
                new_status = st.selectbox(
                    "Update status", STATUSES,
                    index=STATUSES.index(ticket["status"]),
                    key=f"status_{ticket['id']}",
                )
            with col2:
                st.write("")
                if st.button("Save", key=f"save_{ticket['id']}"):
                    try:
                        update = httpx.patch(
                            f"{API_URL}/tickets/{ticket['id']}",
                            json={"status": new_status}, timeout=5,
                        )
                        if update.status_code == 200:
                            st.success("Status updated.")
                            st.rerun()
                        else:
                            st.error(f"Update failed ({update.status_code}): {update.text}")
                    except httpx.HTTPError as exc:
                        st.error(f"API request failed: {exc}")
            if st.button("Delete ticket", key=f"delete_{ticket['id']}"):
                try:
                    deleted = httpx.delete(f"{API_URL}/tickets/{ticket['id']}", timeout=5)
                    if deleted.status_code == 204:
                        st.success("Ticket deleted.")
                        st.rerun()
                    else:
                        st.error(f"Delete failed ({deleted.status_code}): {deleted.text}")
                except httpx.HTTPError as exc:
                    st.error(f"API request failed: {exc}")
