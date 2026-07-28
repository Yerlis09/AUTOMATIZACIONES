window.dash_clientside = {
    clientside: {
        handle_navlink_click: function (path) {
            // Reset all `active` states to false
            var activeStates = [false, false, false];

            // Determine which NavLink was clicked
            if (path === '/seguimiento') {
                activeStates[0] = true;
            } else if (path === '/analisis') {
                activeStates[1] = true;
            } else if (path === '/cobertura') {
                activeStates[2] = true;
            }

            return activeStates;
        },
    },
};
