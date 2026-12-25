# Shop Deactivation

The Shop module is temporarily disabled by default.

## Activation

Set `SHOP_ENABLED=true` only after commercial and security reviews are complete.

## Behavior

- Shop routes are not registered in `backend/main.py` by default.
- Existing Shop database tables and code remain intact for future reactivation.
- No Shop product data is seeded because the router is not active.
