// Input data from Zapier
const api_key = inputData.api_key || 'ODFlMGI1NjgtMDliMy00OWY2LWFjNGYtZDY2NDFhMGNiZDY4';
const workspace_id = inputData.workspace_id || '67c09abfc2815c2660b985e9';

// Debug: Check if inputs are received
if (!api_key) {
    output = { success: false, error: "API key is missing from inputData" };
} else if (!workspace_id) {
    output = { success: false, error: "Workspace ID is missing from inputData" };
} else {
    // Step 1: Fetch all users in the workspace
    const usersUrl = `https://api.clockify.me/api/v1/workspaces/${workspace_id}/users`;

    const usersResponse = await fetch(usersUrl, {
        method: 'GET',
        headers: {
            'X-Api-Key': api_key,
            'Content-Type': 'application/json'
        }
    });

    if (!usersResponse.ok) {
        const errorText = await usersResponse.text();
        output = {
            success: false,
            error: `Failed to fetch users: ${errorText}`,
            status_code: usersResponse.status
        };
    } else {
        const users = await usersResponse.json();
        const userIds = users.map(user => user.id);
        const userNames = users.map(user => user.name);

        // Step 2: Wide date range to get all past and future requests
        const start = '2020-01-01T00:00:00.000Z';
        const end = '2030-12-31T23:59:59.999Z';

        // Step 3: Fetch ALL time-off requests for ALL users with ALL statuses
        // Note: Using pto.api.clockify.me for time-off endpoints
        const timeOffUrl = `https://pto.api.clockify.me/v1/workspaces/${workspace_id}/requests`;

        const requestBody = {
            start: start,
            end: end,
            statuses: ['ALL'],
            users: userIds
        };

        const response = await fetch(timeOffUrl, {
            method: 'POST',
            headers: {
                'X-Api-Key': api_key,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(requestBody)
        });

        if (response.ok) {
            const timeOffRequests = await response.json();
            output = {
                success: true,
                userCount: users.length,
                userNames: userNames.join(', '),
                userIds: userIds.join(', '),
                requestCount: timeOffRequests.count || 0,
                requests: timeOffRequests,
                debug: {
                    usersUrl: usersUrl,
                    timeOffUrl: timeOffUrl,
                    requestBody: requestBody
                }
            };
        } else {
            const errorText = await response.text();
            output = {
                success: false,
                error: errorText,
                status_code: response.status,
                debug: {
                    userCount: users.length,
                    userIds: userIds.join(', ')
                }
            };
        }
    }
}
