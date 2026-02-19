/**
 * Inventory Management JavaScript - Handles product CRUD operations
 */

const API_BASE_URL = '/api';

/**
 * Fetch all products from backend
 */
async function fetchProducts(skip = 0, limit = 10) {
    try {
        const response = await fetch(
            `${API_BASE_URL}/inventory/products?skip=${skip}&limit=${limit}`,
            {
                method: 'GET',
                headers: getAuthHeader()
            }
        );
        
        if (!response.ok) {
            if (response.status === 401) {
                clearToken();
                window.location.href = '/login';
                return null;
            }
            throw new Error(`HTTP ${response.status}`);
        }
        
        return await response.json();
    } catch (error) {
        showAlert('Failed to fetch products: ' + error.message, 'error');
        return null;
    }
}

/**
 * Fetch a single product by ID
 */
async function fetchProduct(productId) {
    try {
        const response = await fetch(
            `${API_BASE_URL}/inventory/products/${productId}`,
            {
                method: 'GET',
                headers: getAuthHeader()
            }
        );
        
        if (!response.ok) {
            throw new Error(`HTTP ${response.status}`);
        }
        
        return await response.json();
    } catch (error) {
        showAlert('Failed to fetch product: ' + error.message, 'error');
        return null;
    }
}

/**
 * Create a new product
 */
async function createProduct(name, description, quantity) {
    try {
        const response = await fetch(
            `${API_BASE_URL}/inventory/products`,
            {
                method: 'POST',
                headers: getAuthHeader(),
                body: JSON.stringify({
                    name,
                    description,
                    quantity: parseInt(quantity) || 0
                })
            }
        );
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || 'Failed to create product');
        }
        
        return data;
    } catch (error) {
        showAlert('Error: ' + error.message, 'error');
        return null;
    }
}

/**
 * Update a product
 */
async function updateProduct(productId, name, description, quantity) {
    try {
        const response = await fetch(
            `${API_BASE_URL}/inventory/products/${productId}`,
            {
                method: 'PUT',
                headers: getAuthHeader(),
                body: JSON.stringify({
                    name: name || undefined,
                    description: description || undefined,
                    quantity: quantity !== undefined ? parseInt(quantity) : undefined
                })
            }
        );
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || 'Failed to update product');
        }
        
        return data;
    } catch (error) {
        showAlert('Error: ' + error.message, 'error');
        return null;
    }
}

/**
 * Delete a product
 */
async function deleteProduct(productId) {
    try {
        const response = await fetch(
            `${API_BASE_URL}/inventory/products/${productId}`,
            {
                method: 'DELETE',
                headers: getAuthHeader()
            }
        );
        
        if (!response.ok) {
            const data = await response.json();
            throw new Error(data.detail || 'Failed to delete product');
        }
        
        return true;
    } catch (error) {
        showAlert('Error: ' + error.message, 'error');
        return false;
    }
}

/**
 * Display products in a table
 */
async function displayProducts() {
    const productsData = await fetchProducts();
    
    if (!productsData) return;
    
    const tbody = document.querySelector('#products-table tbody');
    if (!tbody) return;
    
    tbody.innerHTML = '';
    
    if (productsData.items.length === 0) {
        tbody.innerHTML = '<tr><td colspan="5" style="text-align: center; padding: 20px;">No products found</td></tr>';
        return;
    }
    
    const user = getUser();
    const isAdmin = user && user.role === 'ADMIN';
    
    productsData.items.forEach(product => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${product.id}</td>
            <td><strong>${product.name}</strong></td>
            <td>${product.description || '-'}</td>
            <td><span class="quantity-badge ${product.quantity === 0 ? 'low' : ''}">${product.quantity}</span></td>
            <td>
                ${isAdmin ? `
                    <button class="btn btn-secondary" onclick="editProduct(${product.id})">Edit</button>
                    <button class="btn btn-danger" onclick="confirmDelete(${product.id}, '${product.name}')">Delete</button>
                ` : '<span style="color: #7f8c8d;">View only</span>'}
            </td>
        `;
        tbody.appendChild(row);
    });
}

/**
 * Open add product form
 */
function openAddProductForm() {
    document.getElementById('form-title').textContent = 'Add New Product';
    document.getElementById('product-form').reset();
    document.getElementById('form-product-id').value = '';
    document.getElementById('product-modal').style.display = 'block';
}

/**
 * Edit product - fetch and populate form
 */
async function editProduct(productId) {
    const product = await fetchProduct(productId);
    if (!product) return;
    
    document.getElementById('form-title').textContent = 'Edit Product';
    document.getElementById('form-product-id').value = product.id;
    document.getElementById('form-name').value = product.name;
    document.getElementById('form-description').value = product.description || '';
    document.getElementById('form-quantity').value = product.quantity;
    document.getElementById('product-modal').style.display = 'block';
}

/**
 * Submit product form (create or update)
 */
async function handleProductSubmit(event) {
    event.preventDefault();
    
    const productId = document.getElementById('form-product-id').value;
    const name = document.getElementById('form-name').value.trim();
    const description = document.getElementById('form-description').value.trim();
    const quantity = document.getElementById('form-quantity').value;
    
    if (!name) {
        showAlert('Product name is required', 'error');
        return;
    }
    
    if (parseInt(quantity) < 0) {
        showAlert('Quantity cannot be negative', 'error');
        return;
    }
    
    let result;
    
    if (productId) {
        // Update
        result = await updateProduct(productId, name, description || null, quantity);
    } else {
        // Create
        result = await createProduct(name, description || null, quantity);
    }
    
    if (result) {
        showAlert(`Product ${productId ? 'updated' : 'created'} successfully`, 'success');
        closeProductModal();
        displayProducts();
    }
}

/**
 * Confirm and delete product
 */
function confirmDelete(productId, productName) {
    if (confirm(`Are you sure you want to delete "${productName}"? This action cannot be undone.`)) {
        deleteProductConfirmed(productId);
    }
}

/**
 * Delete product after confirmation
 */
async function deleteProductConfirmed(productId) {
    const success = await deleteProduct(productId);
    if (success) {
        showAlert('Product deleted successfully', 'success');
        displayProducts();
    }
}

/**
 * Close product modal
 */
function closeProductModal() {
    document.getElementById('product-modal').style.display = 'none';
}

/**
 * Close modal when clicking outside
 */
window.onclick = function(event) {
    const modal = document.getElementById('product-modal');
    if (modal && event.target === modal) {
        modal.style.display = 'none';
    }
};

/**
 * Initialize on page load
 */
document.addEventListener('DOMContentLoaded', () => {
    displayUserInfo();
    requireAuth();
    
    const user = getUser();
    if (user && user.role === 'ADMIN') {
        const addBtn = document.querySelector('[onclick="openAddProductForm()"]');
        if (addBtn) addBtn.style.display = 'inline-block';
    }
    
    displayProducts();
});
