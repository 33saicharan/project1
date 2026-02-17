document.addEventListener('DOMContentLoaded', function () {
    const searchInput = document.getElementById('searchInput');
    const searchBtn = document.getElementById('searchBtn');
    const resultsContainer = document.getElementById('resultsContainer');
    const resultsGrid = document.getElementById('resultsGrid');
    const loading = document.getElementById('loading');
    const noResults = document.getElementById('noResults');
    const showMoreBtn = document.getElementById('showMoreBtn');
    const categoryStorefront = document.getElementById('categoryStorefront');

    let allResults = [];
    let visibleCount = 0;
    const ITEMS_PER_PAGE = 3;

    // Storefront Data State
    const storefrontState = {
        fruits: { data: [], expanded: false },
        vegetables: { data: [], expanded: false },
        dairy: { data: [], expanded: false },
        staples: { data: [], expanded: false },
        bakery: { data: [], expanded: false }
    };

    // --- Helper Functions ---

    window.updatePrice = function (select, basePrice, elementId) {
        const factor = parseFloat(select.value);
        const newPrice = (basePrice * factor).toFixed(2);
        const priceEl = document.getElementById(elementId);
        if (priceEl) {
            priceEl.innerHTML = `<small>₹</small>${newPrice}`;
        }
    };

    function generateQuantitySelect(unitType, basePrice, idSuffix) {
        let options = '';
        if (unitType === 'volume') {
            options = `
                <option value="0.5">500 ml</option>
                <option value="1" selected>1 L</option>
                <option value="2">2 L</option>
                <option value="5">5 L</option>
            `;
        } else if (unitType === 'pieces') {
            options = `
                <option value="0.5">6 pcs</option>
                <option value="1" selected>12 pcs</option>
                <option value="2">24 pcs</option>
            `;
        } else if (unitType === 'pack') {
            options = `
                <option value="1" selected>1 Pack</option>
                <option value="2">2 Packs</option>
                <option value="3">3 Packs</option>
            `;
        } else {
            // Default Weight (Kg/g)
            options = `
                <option value="0.25">250 g</option>
                <option value="0.5">500 g</option>
                <option value="1" selected>1 kg</option>
                <option value="2">2 kg</option>
                <option value="5">5 kg</option>
            `;
        }

        return `<select style="padding: 5px; border-radius: 8px; border: 1px solid #dfe6e9; background: white; font-family: inherit; font-size: 0.9rem;" onchange="updatePrice(this, ${basePrice}, 'price-${idSuffix}')">
                    ${options}
                </select>`;
    }

    function createProductCard(item, index, idPrefix = 'res') {
        const isCheapest = index === 0; // Only for search results, strictly speaking
        // For storefront, we might not want 'cheapest' highlight on the first item always? 
        // Let's keep it simple: No cheapest highlight for storefront to keep it clean, or maybe yes?
        // The user asked for clean structure.

        const card = document.createElement('div');
        // Only add 'cheapest' class if it's main search result and indeed the first one
        card.className = `product-card fade-in ${idPrefix === 'res' && isCheapest ? 'cheapest' : ''}`;
        card.style.animationDelay = `${(index % 3) * 0.1}s`;

        const stockClass = item.in_stock ? 'in-stock' : 'out-of-stock';
        const stockText = item.in_stock ? 'In Stock' : 'Out of Stock';
        const uniqueId = `${idPrefix}-${index}-${item.platform.replace(/\s+/g, '')}`;

        card.innerHTML = `
            <div style="text-align: center; margin-bottom: 1rem;">
                <img src="${item.image}" alt="${item.platform}" style="width: 80px; height: 80px; object-fit: contain; filter: drop-shadow(0 4px 6px rgba(0,0,0,0.1));">
            </div>
            <div class="platform-name" style="font-size: 0.8rem; color: #888;">${item.platform}</div>
            <div style="font-weight: 700; font-size: 1.1rem; margin-bottom: 5px; color: var(--dark);">${item.product_name}</div>
            
            <div style="margin-bottom: 10px;">
                ${generateQuantitySelect(item.unit_type, item.price, uniqueId)}
            </div>

            <div class="product-price" id="price-${uniqueId}">
                <small>₹</small>${item.price}
            </div>
            <span class="stock-status ${stockClass}">
                <i class="fas fa-circle" style="font-size: 6px; vertical-align: middle;"></i> ${stockText}
            </span>
            <div style="margin-top: 1rem; display: flex; gap: 10px;">
                <button onclick="showPriceEngine('${item.product_name}')" class="buy-btn" style="flex: 1; background: var(--primary);">
                    Compare <i class="fas fa-chart-line"></i>
                </button>
                <a href="${item.url}" target="_blank" class="buy-btn" style="background: var(--dark); width: 50px; padding: 15px 0;">
                    <i class="fas fa-shopping-cart"></i>
                </a>
            </div>
        `;
        return card;
    }

    // --- Price Engine Logic ---

    window.showPriceEngine = function (productName) {
        const modal = document.getElementById('priceEngineModal');
        const header = document.getElementById('engineHeader');
        const body = document.getElementById('comparisonBody');

        modal.style.display = 'flex';
        header.innerHTML = '<p>Loading Engine Data...</p>';
        body.innerHTML = '';

        fetch(`/products/api/details/?name=${encodeURIComponent(productName)}`)
            .then(res => res.json())
            .then(data => {
                if (data.error) {
                    header.innerHTML = `<p style="color:var(--danger)">${data.error}</p>`;
                    return;
                }

                header.innerHTML = `
                    <div class="category-badge">${data.category}</div>
                    <h1 style="font-size: 4rem; margin: 0.5rem 0 0.2rem; font-weight: 800;">${data.name}</h1>
                    <p style="font-size: 1.2rem; opacity: 0.7;">${data.description}</p>
                `;

                body.innerHTML = data.comparison.map(p => `
                    <tr>
                        <td>
                            <div class="platform-cell">
                                <i class="fas fa-shopping-bag" style="color:${p.color}"></i>
                                <span>${p.platform}</span>
                            </div>
                        </td>
                        <td style="font-size: 1.2rem;">₹${p.price.toFixed(2)}</td>
                        <td>
                            <a href="${p.url}" target="_blank" class="buy-action-btn" 
                               style="background: ${p.color}; color: ${isLight(p.color) ? '#000' : '#fff'}">
                                Buy on ${p.platform}
                            </a>
                        </td>
                    </tr>
                `).join('');
            })
            .catch(err => {
                header.innerHTML = '<p style="color:var(--danger)">Failed to connect to Price Engine.</p>';
            });
    };

    window.closePriceEngine = function () {
        document.getElementById('priceEngineModal').style.display = 'none';
    };

    function isLight(color) {
        const hex = color.replace('#', '');
        const r = parseInt(hex.substring(0, 2), 16);
        const g = parseInt(hex.substring(2, 4), 16);
        const b = parseInt(hex.substring(4, 6), 16);
        const brightness = ((r * 299) + (g * 587) + (b * 114)) / 1000;
        return brightness > 155;
    }


    // --- Image Fallback Logic (if any) ---
    // (Included in services logic, frontend assumes valid URLs)


    // --- Storefront Logic ---

    function initStorefront() {
        const categories = ['Fruits', 'Vegetables', 'Dairy & Breakfast', 'Kitchen Staples', 'Snacks & Munchies'];

        categories.forEach(cat => {
            // Internal mapping for IDs
            const idMap = {
                'Fruits': 'fruits',
                'Vegetables': 'vegetables',
                'Dairy & Breakfast': 'dairy',
                'Kitchen Staples': 'staples',
                'Snacks & Munchies': 'bakery'
            };
            const id = idMap[cat];

            fetch(`/products/api/list/?category=${encodeURIComponent(cat)}`)
                .then(res => res.json())
                .then(data => {
                    if (data.results) {
                        storefrontState[id].data = data.results;
                        renderStorefrontCategory(id);
                    }
                })
                .catch(err => console.error(`Failed to load ${cat}`, err));
        });
    }

    function renderStorefrontCategory(category) {
        const container = document.getElementById(`storefront-${category}`);
        if (!container) return;

        container.innerHTML = '';
        const state = storefrontState[category];

        // Show 3 if collapsed, all if expanded
        const itemsToShow = state.expanded ? state.data : state.data.slice(0, 3);

        itemsToShow.forEach((item, index) => {
            const card = createProductCard(item, index, `cat-${category}`);
            container.appendChild(card);
        });

        // Update button text logic could be handled here if button ID was unique
        // Using global toggle logic instead
    }

    window.toggleCategory = function (category) {
        const state = storefrontState[category];
        state.expanded = !state.expanded;
        renderStorefrontCategory(category);

        // Update Button Text
        // Finding the button relative to the container is tricky without IDs.
        // Assuming button follows the grid in DOM structure
        const container = document.getElementById(`storefront-${category}`);
        const btn = container.nextElementSibling.querySelector('button');
        if (btn) {
            btn.innerText = state.expanded ? 'Show Less' : 'Show More';
        }
    };


    // --- Search Logic ---

    window.searchCategory = function (category) {
        searchInput.value = category;
        performSearch();
        document.querySelector('.hero-section').scrollIntoView({ behavior: 'smooth' });
    };

    function performSearch() {
        const query = searchInput.value.trim();

        // UI Elements to toggle
        const categoriesSection = document.querySelector('.categories-section');
        const heroTitle = document.querySelector('.hero-title');
        const heroSubtitle = document.querySelector('.hero-subtitle');

        if (!query) {
            // Restore everything
            if (categoriesSection) categoriesSection.style.display = 'block';
            if (heroTitle) heroTitle.style.display = 'block';
            if (heroSubtitle) heroSubtitle.style.display = 'block';
            categoryStorefront.style.display = 'block';
            resultsContainer.style.display = 'none';
            return;
        }

        // Update Header
        const resultsHeader = resultsContainer.querySelector('.section-title');
        if (resultsHeader) resultsHeader.innerText = `Results for "${query}"`;

        // Hide distractions
        if (categoriesSection) categoriesSection.style.display = 'none';
        if (heroTitle) heroTitle.style.display = 'none';
        if (heroSubtitle) heroSubtitle.style.display = 'none';

        categoryStorefront.style.display = 'none';
        resultsContainer.style.display = 'none';
        resultsGrid.innerHTML = '';
        resultsGrid.style.display = 'grid';
        noResults.style.display = 'none';
        loading.style.display = 'block';
        showMoreBtn.style.display = 'none';

        allResults = [];
        visibleCount = 0;

        fetch(`/products/api/list/?q=${encodeURIComponent(query)}`)
            .then(response => response.json())
            .then(data => {
                loading.style.display = 'none';

                // Render Suggestions
                const suggestionsContainer = document.getElementById('suggestionsContainer');
                if (suggestionsContainer) {
                    suggestionsContainer.innerHTML = '';
                    if (data.suggestions && data.suggestions.length > 0) {
                        data.suggestions.forEach(item => {
                            const chip = document.createElement('button');
                            chip.innerText = item;
                            chip.style.cssText = `
                                padding: 8px 16px; border-radius: 20px; border: 1px solid var(--primary); 
                                background: rgba(255,255,255,0.5); color: var(--primary); cursor: pointer; 
                                font-weight: 600; transition: all 0.2s;
                            `;
                            chip.onmouseover = () => { chip.style.background = 'var(--primary)'; chip.style.color = 'white'; };
                            chip.onmouseout = () => { chip.style.background = 'rgba(255,255,255,0.5)'; chip.style.color = 'var(--primary)'; };
                            chip.onclick = () => {
                                searchInput.value = item;
                                performSearch();
                            };
                            suggestionsContainer.appendChild(chip);
                        });
                    }
                }

                if (data.results && data.results.length > 0) {
                    allResults = data.results;
                    renderSearchResults();
                    resultsContainer.style.display = 'block';
                } else {
                    noResults.style.display = 'block';
                }
            })
            .catch(error => {
                console.error('Error:', error);
                loading.style.display = 'none';
            });
    }

    function renderSearchResults() {
        const nextBatch = allResults.slice(visibleCount, visibleCount + ITEMS_PER_PAGE);

        if (nextBatch.length === 0) return;

        nextBatch.forEach((item, index) => {
            const realIndex = visibleCount + index;
            const card = createProductCard(item, realIndex, 'res');
            resultsGrid.appendChild(card);
        });

        visibleCount += nextBatch.length;

        if (visibleCount < allResults.length) {
            showMoreBtn.style.display = 'block';
        } else {
            showMoreBtn.style.display = 'none';
        }
    }

    searchBtn.addEventListener('click', performSearch);
    searchInput.addEventListener('keypress', function (e) {
        if (e.key === 'Enter') {
            performSearch();
        }
    });

    showMoreBtn.addEventListener('click', renderSearchResults);

    // Initialize
    initStorefront();
});
