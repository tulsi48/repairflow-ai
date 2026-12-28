SELECT t.name AS technician, s.slot, c.name AS customer
FROM repair.schedule s JOIN repair.technicians t ON t.id=s.technician
JOIN repair.customers c ON c.id=s.customer
WHERE s.day=(now() AT TIME ZONE 'Asia/Kolkata')::date + 1
ORDER BY t.id, s.slot;
