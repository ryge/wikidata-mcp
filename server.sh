BASE_PATH=$(dirname $0)

echo "ARGS: $*" 

#echo "$BASE_PATH/.venv/bin/activate"
source "$BASE_PATH/.venv/bin/activate"

#echo "$BASE_PATH/server.py"
python "$BASE_PATH/server.py" $*

#echo "deactivating"
deactivate
