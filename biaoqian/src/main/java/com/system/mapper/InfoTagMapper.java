package com.system.mapper;

import com.system.entity.InfoTag;
import org.apache.ibatis.annotations.Param;
import java.util.List;

public interface InfoTagMapper {
    int insert(InfoTag infoTag);
    
    int deleteByInfoId(@Param("infoId") Long infoId);
    
    int deleteByTagId(@Param("tagId") Long tagId);
    
    List<InfoTag> findByInfoId(@Param("infoId") Long infoId);
}

