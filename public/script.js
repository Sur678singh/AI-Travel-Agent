// Configuration
const API_URL = 'https://ai-travel-agent-znkc.onrender.com/TravelRes';

// DOM Elements
const searchForm = document.getElementById('searchForm');
const queryInput = document.getElementById('queryInput');
const searchBtn = document.getElementById('searchBtn');
const loadingState = document.getElementById('loadingState');
const errorState = document.getElementById('errorState');
const errorText = document.getElementById('errorText');
const resultsSection = document.getElementById('resultsSection');

// Tab Elements
const tabButtons = document.querySelectorAll('.tab-btn');
const tabContents = document.querySelectorAll('.tab-content');

// Results Elements
const flightsList = document.getElementById('flightsList');
const hotelsList = document.getElementById('hotelsList');
const recommendationText = document.getElementById('recommendationText');

// Summary Elements
const summaryOrigin = document.getElementById('summaryOrigin');
const summaryDestination = document.getElementById('summaryDestination');
const summaryDeparture = document.getElementById('summaryDeparture');
const summaryReturn = document.getElementById('summaryReturn');

// Event Listeners
searchForm.addEventListener('submit', handleSearch);
tabButtons.forEach(btn => {
    btn.addEventListener('click', handleTabSwitch);
});

// Search Handler
async function handleSearch(e) {
    e.preventDefault();

    const query = queryInput.value.trim();
    if (!query) return;

    // Show loading state
    showLoadingState();
    hideErrorState();
    hideResultsSection();

    try {
        // Disable search button
        searchBtn.disabled = true;
        searchBtn.innerHTML = '<span>Searching...</span>';

        // Fetch results from backend
        const response = await fetch(API_URL, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ query: query })
        });

        if (!response.ok) {
            throw new Error(`API Error: ${response.status}`);
        }

        const data = await response.json();

        // Process and display results
        displayResults(data);
        showResultsSection();
        hideLoadingState();

    } catch (error) {
        console.error('Error:', error);
        showErrorState(error.message || 'Failed to fetch travel recommendations. Please try again.');
        hideLoadingState();
    } finally {
        // Re-enable search button
        searchBtn.disabled = false;
        searchBtn.innerHTML = '<span>Search</span><svg class="btn-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="8"></circle><path d="m21 21-4.35-4.35"></path></svg>';
    }
}

// Display Results
function displayResults(data) {
    // Update summary
    summaryOrigin.textContent = data.origin || 'N/A';
    summaryDestination.textContent = data.destination || 'N/A';
    summaryDeparture.textContent = formatDate(data.departure_date) || 'N/A';
    summaryReturn.textContent = formatDate(data.return_date) || 'N/A';

    // Display flights
    displayFlights(data.flight_results || []);

    // Display hotels
    displayHotels(data.hotel_results || []);

    // Display recommendation
    displayRecommendation(data.recommendations || 'No recommendation available');

    // Switch to flights tab by default
    switchTab('flights');
}

// Display Flights
function displayFlights(flights) {
    if (!flights || flights.length === 0) {
        flightsList.innerHTML = `
            <div class="empty-state">
                <p>No flights found for this route.</p>
            </div>
        `;
        return;
    }

    flightsList.innerHTML = flights.map((flight, index) => `
        <div class="flight-card">
            <div class="flight-header">
                <div class="flight-icon">✈️</div>
                <div class="flight-airline">${flight.provider || 'Airline'}</div>
            </div>
            <div class="flight-price">$${formatPrice(flight.price)}</div>
            <span class="flight-badge">Option ${index + 1}</span>
        </div>
    `).join('');
}

// Display Hotels
function displayHotels(hotels) {
    if (!hotels || hotels.length === 0) {
        hotelsList.innerHTML = `
            <div class="empty-state">
                <p>No hotels found for this destination.</p>
            </div>
        `;
        return;
    }

    hotelsList.innerHTML = hotels.map((hotel, index) => {
        const rating = hotel.rating || 0;
        const stars = '★'.repeat(Math.round(rating)) + '☆'.repeat(5 - Math.round(rating));

        return `
            <div class="hotel-card">
                <div class="hotel-name">${hotel.name || 'Hotel'}</div>
                <div class="hotel-rating">
                    <span class="hotel-stars">${stars}</span>
                    <span class="hotel-rating-value">${rating > 0 ? rating.toFixed(1) : 'N/A'}</span>
                </div>
                <div class="hotel-price">${formatPrice(hotel.price)}/night</div>
            </div>
        `;
    }).join('');
}

// Display Recommendation
function displayRecommendation(recommendation) {
    recommendationText.innerText = recommendation || 'No recommendation available';
}

// Tab Switching
function handleTabSwitch(e) {
    const tabName = e.currentTarget.dataset.tab;
    switchTab(tabName);

    // Update active tab button
    tabButtons.forEach(btn => btn.classList.remove('active'));
    e.currentTarget.classList.add('active');
}

function switchTab(tabName) {
    tabContents.forEach(content => content.classList.remove('active'));
    document.getElementById(`${tabName}Tab`).classList.add('active');

    // Update button state
    tabButtons.forEach(btn => {
        if (btn.dataset.tab === tabName) {
            btn.classList.add('active');
        } else {
            btn.classList.remove('active');
        }
    });
}

// State Management
function showLoadingState() {
    loadingState.classList.remove('hidden');
}

function hideLoadingState() {
    loadingState.classList.add('hidden');
}

function showErrorState(message) {
    errorText.textContent = message;
    errorState.classList.remove('hidden');
}

function hideErrorState() {
    errorState.classList.add('hidden');
}

function showResultsSection() {
    resultsSection.classList.remove('hidden');
    resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function hideResultsSection() {
    resultsSection.classList.add('hidden');
}

// Utility Functions
function formatDate(dateString) {
    if (!dateString) return '';
    try {
        const date = new Date(dateString);
        return date.toLocaleDateString('en-US', { 
            month: 'short', 
            day: 'numeric', 
            year: 'numeric' 
        });
    } catch {
        return dateString;
    }
}

function formatPrice(price) {
    if (typeof price === 'number') {
        return price.toLocaleString('en-US', { 
            minimumFractionDigits: 0, 
            maximumFractionDigits: 0 
        });
    }
    return price || '0';
}

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    console.log('TravelAI loaded successfully');
    console.log('Backend API URL:', API_URL);
    console.log('Make sure your FastAPI backend is running on http://localhost:8000');
});