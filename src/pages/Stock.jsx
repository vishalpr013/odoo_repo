import { useEffect, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { useCache } from '../CacheContext';
import { api } from '../api';
import { useAuth } from '../AuthContext';

export const Stock = () => {
  const { getWarehouses, getProducts } = useCache();
  const [searchParams] = useSearchParams();
  const [stock, setStock] = useState([]);
  const [warehouses, setWarehouses] = useState([]);
  const [products, setProducts] = useState([]);
  const [filters, setFilters] = useState({
    product_id: searchParams.get('product_id') || '',
    warehouse_id: '',
    category: ''
  });

  useEffect(() => {
    loadMasterData();
  }, []);

  useEffect(() => {
    loadStock();
  }, [filters]);

  const loadMasterData = async () => {
    const [whs, prods] = await Promise.all([getWarehouses(), getProducts()]);
    setWarehouses(whs);
    setProducts(prods);
  };

  const loadStock = async () => {
    const data = await api.getStock(filters);
    setStock(data);
  };

  const categories = [...new Set(products.map(p => p.category))];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Stock Overview</h1>
        <p className="text-gray-600 mt-1">Current inventory levels across all locations</p>
      </div>

      <div className="bg-white rounded-lg shadow-md p-6">
        <div className="grid grid-cols-3 gap-4 mb-6">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">Product</label>
            <select value={filters.product_id} onChange={(e) => setFilters({ ...filters, product_id: e.target.value })} className="w-full px-3 py-2 border border-gray-300 rounded-lg">
              <option value="">All Products</option>
              {products.map(p => <option key={p.id} value={p.id}>{p.name}</option>)}
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">Warehouse</label>
            <select value={filters.warehouse_id} onChange={(e) => setFilters({ ...filters, warehouse_id: e.target.value })} className="w-full px-3 py-2 border border-gray-300 rounded-lg">
              <option value="">All Warehouses</option>
              {warehouses.map(w => <option key={w.id} value={w.id}>{w.name}</option>)}
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">Category</label>
            <select value={filters.category} onChange={(e) => setFilters({ ...filters, category: e.target.value })} className="w-full px-3 py-2 border border-gray-300 rounded-lg">
              <option value="">All Categories</option>
              {categories.map(c => <option key={c} value={c}>{c}</option>)}
            </select>
          </div>
        </div>

        <table className="w-full">
          <thead>
            <tr className="border-b border-gray-200">
              <th className="text-left py-3 px-4 text-sm font-medium text-gray-700">Product</th>
              <th className="text-left py-3 px-4 text-sm font-medium text-gray-700">SKU</th>
              <th className="text-left py-3 px-4 text-sm font-medium text-gray-700">Warehouse</th>
              <th className="text-left py-3 px-4 text-sm font-medium text-gray-700">Location</th>
              <th className="text-right py-3 px-4 text-sm font-medium text-gray-700">Quantity</th>
              <th className="text-left py-3 px-4 text-sm font-medium text-gray-700">Actions</th>
            </tr>
          </thead>
          <tbody>
            {stock.map((item) => (
              <tr key={item.id} className="border-b border-gray-100 hover:bg-gray-50">
                <td className="py-3 px-4 font-medium">{item.product_name}</td>
                <td className="py-3 px-4 font-mono text-sm text-gray-600">{item.product_sku}</td>
                <td className="py-3 px-4">{item.warehouse_name}</td>
                <td className="py-3 px-4">{item.location_name}</td>
                <td className="py-3 px-4 text-right font-medium">{parseFloat(item.quantity).toFixed(0)}</td>
                <td className="py-3 px-4">
                  <Link to={`/ledger?product_id=${item.product_id}&warehouse_id=${item.warehouse_id}&location_id=${item.location_id}`} className="text-blue-600 hover:text-blue-700 text-sm">
                    View Ledger
                  </Link>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};
