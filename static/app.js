const $ = (id) => document.getElementById(id);

function render(data) {
  $("bike-count").textContent = data.bike_count;
  $("condition-label").textContent = data.status.label;
  $("condition-description").textContent = data.status.description;

  $("condition-indicator").className =
    `condition-indicator ${data.status.level}`;
  $("condition-label").className = `condition-label ${data.status.level}`;

  $("updated-time").textContent = `Updated ${data.server_time}`;

  const deviceDot = $("device-state").querySelector(".device-dot");
  if (data.device_online) {
    deviceDot.classList.add("online");
    $("device-state").lastChild.textContent = " Device connected";
  } else {
    deviceDot.classList.remove("online");
    $("device-state").lastChild.textContent = " Awaiting device data";
  }
}

async function refreshStatus() {
  try {
    const response = await fetch("/api/status", { cache: "no-store" });
    if (!response.ok) throw new Error("Status request failed");
    render(await response.json());
  } catch (error) {
    $("updated-time").textContent = "Unable to reach server";
  }
}

refreshStatus();
window.setInterval(refreshStatus, 2000);
