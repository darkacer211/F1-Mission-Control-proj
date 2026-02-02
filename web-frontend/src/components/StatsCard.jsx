import React from 'react';

const Card = ({ title, value, unit, warning }) => {
    return (
        <div className={`p-4 rounded-lg shadow-md ${warning ? 'bg-red-900 border border-red-500' : 'bg-gray-800 border border-gray-700'}`}>
            <h3 className="text-gray-400 text-sm font-medium uppercase">{title}</h3>
            <div className="mt-2 flex items-baseline">
                <span className="text-3xl font-bold text-white">{value}</span>
                {unit && <span className="ml-1 text-gray-500">{unit}</span>}
            </div>
        </div>
    );
};

export default Card;
